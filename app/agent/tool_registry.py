from app.tools.read import read_note
from app.storage.database import (
    create_pending_change,
    get_pending_changes,
    update_proposal_status,
)

from app.tools.write import (
    get_note_hash,
    read_note_with_hash,
    apply_text_edit,
    apply_append,
    validate_note_path,
    validate_content,
)



# Longer than this and the model would only see the top of the note.
READ_NOTE_LIMIT = 7000


async def read_note_tool(note_path: str) -> str:
    """Read a Markdown note from the Obsidian vault."""
    text = read_note(note_path)

    if len(text) <= READ_NOTE_LIMIT:
        return text

    return (
        text[:READ_NOTE_LIMIT]
        + f"\n\n...[NOT COMPLETE: this note has {len(text)} characters and "
        "only the first part is shown. Use explain_note to cover all of it.]"
    )


async def propose_create_note(
    note_path: str,
    content: str,
    chat_id: int,
    user_id: int,
) -> dict:
    """Prepare a new note for approval without writing it."""

    validate_content(content)

    vault_path, target_path = validate_note_path(note_path)


    if target_path.exists():
        raise FileExistsError(
            f"A note already exists at: {note_path}"
        )

    proposal_id = create_pending_change(
        chat_id=chat_id,
        user_id=user_id,
        operation="create",
        note_path=note_path,
        content=content
    )

    return {
        "approval_required": True,
        "proposal_id": proposal_id,
        "operation": "create",
        "note_path": note_path,
        "preview": content[:1500],
        "message": "Note creation prepared. Waiting for approval.",
    }


async def propose_update_note(
    note_path: str,
    content: str,
    chat_id: int,
    user_id: int,
) -> dict:
    """Prepare an existing note edit for approval."""

    original_hash = get_note_hash(note_path)

    proposal_id = create_pending_change(
        chat_id=chat_id,
        user_id=user_id,
        operation="update",
        note_path=note_path,
        content=content,
        original_hash=original_hash,
    )

    return {
        "approval_required": True,
        "proposal_id": proposal_id,
        "operation": "update",
        "note_path": note_path,
        "preview": content[:1500],
        "message": "Note edit prepared. Waiting for approval.",
    }


async def propose_edit_note(
    note_path: str,
    old_text: str,
    new_text: str,
    chat_id: int,
    user_id: int,
) -> dict:
    """
    Prepare a small edit: replace ONE exact piece of text in a note.
    Nothing is written until the user approves.
    """

    current, original_hash = read_note_with_hash(note_path)

    new_content = apply_text_edit(current, old_text, new_text)
    validate_content(new_content)

    proposal_id = create_pending_change(
        chat_id=chat_id,
        user_id=user_id,
        operation="update",
        note_path=note_path,
        content=new_content,
        original_hash=original_hash,
    )

    return {
        "approval_required": True,
        "proposal_id": proposal_id,
        "operation": "edit",
        "note_path": note_path,
        "message": (
            "Edit prepared. The user will now see Approve and Reject "
            "buttons with the exact change. Nothing is saved yet."
        ),
    }


async def propose_append_note(
    note_path: str,
    text: str,
    chat_id: int,
    user_id: int,
) -> dict:
    """
    Prepare adding text to the END of a note.
    Nothing is written until the user approves.
    """

    current, original_hash = read_note_with_hash(note_path)

    new_content = apply_append(current, text)
    validate_content(new_content)

    proposal_id = create_pending_change(
        chat_id=chat_id,
        user_id=user_id,
        operation="update",
        note_path=note_path,
        content=new_content,
        original_hash=original_hash,
    )

    return {
        "approval_required": True,
        "proposal_id": proposal_id,
        "operation": "append",
        "note_path": note_path,
        "message": (
            "Addition prepared. The user will now see Approve and Reject "
            "buttons with the exact change. Nothing is saved yet."
        ),
    }


async def propose_delete_note(
    note_path: str,
    chat_id: int,
    user_id: int,
) -> dict:
    """
    Prepare deleting a WHOLE note. Nothing is deleted until the user
    taps the confirmation button.
    """

    _, original_hash = read_note_with_hash(note_path)  # must exist

    proposal_id = create_pending_change(
        chat_id=chat_id,
        user_id=user_id,
        operation="delete",
        note_path=note_path,
        content="",
        original_hash=original_hash,
    )

    return {
        "approval_required": True,
        "proposal_id": proposal_id,
        "operation": "delete",
        "note_path": note_path,
        "message": (
            "Deletion prepared. The user will now be asked to confirm. "
            "Nothing is deleted yet. Tell the user which note you "
            "prepared to delete."
        ),
    }

TOOLS = {
    "read_note": {
        "description": "Read the full contents of a specific Markdown note.",
        "function": read_note_tool,
    },
    "propose_create_note": {
        "description": "Prepare a new Obsidian note for user approval. Does not write directly.",
        "function": propose_create_note,
    },
    "propose_update_note": {
        "description": "Prepare an edit to an existing Obsidian note for user approval. Does not write directly.",
        "function": propose_update_note,
    },
    "propose_edit_note": {
        "description": "Prepare replacing one exact piece of text in a note, for user approval.",
        "function": propose_edit_note,
    },
    "propose_append_note": {
        "description": "Prepare adding text to the end of a note, for user approval.",
        "function": propose_append_note,
    },
    "propose_delete_note": {
        "description": "Prepare deleting a whole note, for user confirmation.",
        "function": propose_delete_note,
    }
}


def get_tool(name: str) -> dict | None:
    """Get a registered tool by its name."""
    return TOOLS.get(name)


def get_available_tools() -> list[dict]:
    """Return tool names and descriptions for the agent."""
    return [
        {
            "name": name,
            "description": tool["description"],
        }
        for name, tool in TOOLS.items()
    ]
