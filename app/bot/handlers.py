import asyncio
import logging
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    Message, InlineKeyboardButton,InlineKeyboardMarkup, CallbackQuery)
from contextlib import asynccontextmanager
from aiogram.filters.command import CommandObject
from datetime import datetime, timezone
from app.storage.memory import clear_history, get_history, save_message
from app.tools.read import read_note
from app.agent.loop import run_agent
from app.storage.database import get_pending_changes, get_proposal, update_proposal_status
from app.tools.write import create_note, update_note, delete_note


router = Router()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def keep_typing(message : Message):
    """to keep showing 'typing...' if the response took a while"""
    async def repeat():
        while True:
            try:
                await message.bot.send_chat_action(
                    chat_id= message.chat.id,
                    action="typing"
                )
            except Exception:
                pass
            await asyncio.sleep(4)

    task = asyncio.create_task(repeat())

    try:
        yield
    finally:
        task.cancel()

async def send_pending_proposal(
    message: Message,
    chat_id: int,
    user_id: int,
    created_after: str,
):
    proposals = get_pending_changes(chat_id, user_id, created_after)

    for proposal in proposals:
        if proposal["operation"] == "delete":
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(
                        text="🗑️ Yes, delete this note",
                        callback_data=f"approve:{proposal['proposal_id']}",
                    )],
                    [InlineKeyboardButton(
                        text="↩️ No, keep it",
                        callback_data=f"reject:{proposal['proposal_id']}",
                    )],
                ]
            )
        else:
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="✅ Approve",
                            callback_data=f"approve:{proposal['proposal_id']}",
                        ),
                        InlineKeyboardButton(
                            text="❌ Reject",
                            callback_data=f"reject:{proposal['proposal_id']}",
                        ),
                    ]
                ]
            )

        # Same level as the if/else above: runs once per proposal.
        await message.answer(
            f"Proposal: {proposal['operation']} → {proposal['note_path']}",
            reply_markup=keyboard,
        )



@router.callback_query(F.data.startswith(("approve:", "reject:")))
async def decision_callback(callback: CallbackQuery):
    action, proposal_id = callback.data.split(":", 1)
    proposal = get_proposal(proposal_id)

    if proposal is None:
        await callback.answer("Proposal not found.", show_alert=True)
        return

    # Has it expired? (proposals last 30 minutes)
    if datetime.fromisoformat(proposal["expires_at"]) < datetime.now(timezone.utc):
        update_proposal_status(proposal_id, "pending", "expired")
        await callback.message.edit_text("This proposal expired. Ask me again.")
        await callback.answer()
        return

    if action == "reject":
        done = update_proposal_status(proposal_id, "pending", "rejected")
        text = "Rejected. Nothing was changed." if done else "Already handled."

    else:
        # Claim it first, so a double-tap can't apply it twice.
        if not update_proposal_status(proposal_id, "pending", "approved"):
            await callback.answer("Already handled.", show_alert=True)
            return

        try:
            op = proposal["operation"]
            path = proposal["note_path"]

            if op == "create":
                result = create_note(path, proposal["content"])
            elif op == "update":
                result = update_note(path, proposal["content"], proposal["original_hash"])
            else:  # delete
                result = delete_note(path, proposal["original_hash"])

            update_proposal_status(proposal_id, "approved", "completed")
            text = f"Approved: {result}"

        except Exception as error:
            update_proposal_status(proposal_id, "approved", "failed")
            text = f" Could not apply the change: {error}"

    await callback.message.edit_text(text)  # also removes the buttons
    await callback.answer()



@router.message(Command("start"))
async def start_command(message : Message ):
    await message.answer("Agentic knowledge management system is online..")


@router.message(Command("reindex"))
async def reindex_command():
    pass


@router.message(Command('read'))
async def read_command(
    message : Message,
    command : CommandObject
):
    note_path = (command.args or "").strip()

    if not note_path:
        await message.answer(
            "Usage : /read <note_path>\n"
            "Example: /read notes/mynote.md"
        )
        return

    try:
        content = read_note(note_path)

        max_length =  3500

        if len(content) > max_length:
            content = (content[:max_length] + "\n\n...[note truncated]")

        await message.answer(f"{note_path}\n\n{content}")

    except (ValueError, FileNotFoundError, OSError, UnicodeError) as error:
        
        await message.answer(f"an error occured: {error}")        




@router.message()
async def chat_handler(message: Message):

    if not message.text:
        return

    if message.text.startswith("/"):
        return

    user = message.from_user

    if user is None:
        return

    chat_id = message.chat.id
    user_id = user.id
    prompt = message.text.strip()

    if not prompt:
        return

    await message.bot.send_chat_action(
        chat_id=chat_id,
        action="typing"
    )

    try:
        request_started_at = datetime.now(timezone.utc).isoformat()
        history = get_history(chat_id, user_id)

        async with keep_typing(message):

            print("DEBUG: About to call run_agent")

            answer = await run_agent(
                prompt,
                history=history,
                chat_id=chat_id,
                user_id=user_id
            )

            print("DEBUG: run_agent returned:", repr(answer))

        save_message(chat_id, user_id, 'user', prompt)
        save_message(chat_id, user_id,'assistant', answer)

        for start in range(0, len(answer), 3500):
            await message.answer(
                answer[start:start + 3500]
            )

        await send_pending_proposal(
            message, chat_id, user_id, request_started_at
        )

    except Exception as e:
        logger.exception("chat handler failed")
        await message.answer(f"An error occurred: {e}")


