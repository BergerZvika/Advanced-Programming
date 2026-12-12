"""
Step 8 - THE PROJECT: a RAG system exposed as an MCP server.

Everything we built in steps 2-5 (chunking, embeddings, vector index) now lives
behind an MCP server. ANY MCP host -- our own agent with a local model (step 9), Claude Code, an IDE, or our
own agent in step 9 -- can plug it in and answer questions about the handbook.

    Host (LLM) --tools/call search_handbook--> this server --> VectorIndex.search()
               <---- passages with ids -------

What it offers:
  tools      search_handbook  (read-only)  -- the R of RAG
             list_documents   (read-only)
             read_document    (read-only)
             add_note         (WRITES)     -- adds knowledge and re-indexes
             delete_note      (DESTRUCTIVE)-- removes a note
  resources  handbook://{name}             -- a full document, read by the app
  prompts    ask_handbook                  -- "answer with citations" template

Run the test client:   python step8_rag_mcp_server/test_client.py
Run over HTTP:         python step8_rag_mcp_server/rag_server.py --http 8000
Use it from an MCP host:    see step9_agent/ and step10_connect_to_claude/
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Annotated

from pydantic import Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from mcp.server import MCPServer  # noqa: E402
from mcp.server.mcpserver.exceptions import ToolError  # noqa: E402
from mcp.types import ToolAnnotations  # noqa: E402
from rag_core import HANDBOOK_DIR, ROOT, VectorIndex, load_documents  # noqa: E402

NOTES_DIR = ROOT / "data" / "notes"          # knowledge added at run time (add_note)
NOTES_DIR.mkdir(parents=True, exist_ok=True)


def log(msg: str) -> None:
    print(f"[rag_server] {msg}", file=sys.stderr, flush=True)   # stdout is the protocol!


def all_documents() -> dict[str, str]:
    docs = load_documents(HANDBOOK_DIR)
    docs.update({f"notes/{n}": t for n, t in load_documents(NOTES_DIR).items()})
    return docs


index = VectorIndex.build(all_documents())     # built once, when the server starts

mcp = MCPServer(
    "aps404-handbook",
    instructions=(
        "Knowledge base for course APS-404 (grading, deadlines, exams, staff, projects, "
        "AI policy, lab setup). For any question about the course call search_handbook "
        "first and cite the passage ids you used."
    ),
)


# ------------------------------------------------------------------ tools
@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_handbook(
    query: Annotated[str, Field(description="The question or keywords, in English")],
    k: Annotated[int, Field(ge=1, le=10, description="How many passages to return")] = 3,
) -> str:
    """Semantic search over the APS-404 course handbook.

    Returns the k most relevant passages, each with an id like [grading.md#2]
    that should be cited in the answer. Search again with other words if the
    passages do not contain the answer.
    """
    hits = index.search(query, k)
    log(f"search {query!r} -> {[h.chunk.id for h in hits]}")
    if not hits:
        return "No passage matched. Try different keywords (the handbook is in English)."
    return "\n\n".join(
        f"[{h.chunk.id}] {h.chunk.heading} (score {h.score:.2f})\n{h.chunk.text}" for h in hits
    )


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def list_documents() -> list[str]:
    """List the names of all documents in the knowledge base."""
    return sorted(all_documents())


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def read_document(name: Annotated[str, Field(description="A name from list_documents")]) -> str:
    """Return the full text of one document."""
    docs = all_documents()
    if name not in docs:
        raise ToolError(f"No document {name!r}. Call list_documents to see the valid names.")
    return docs[name]


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False))
def add_note(
    title: Annotated[str, Field(max_length=80, description="Short title of the note")],
    text: Annotated[str, Field(max_length=4000, description="The note, in English")],
) -> str:
    """Add a new note to the knowledge base and re-index, so it is searchable at once."""
    global index
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "note"
    path = NOTES_DIR / f"{slug}.md"          # the slug cannot contain "/" or "..": safe path
    path.write_text(f"# {title}\n\n{text}\n", encoding="utf-8")
    index = VectorIndex.build(all_documents())
    log(f"added {path.name}")
    return f"Saved notes/{path.name}. The index now has {len(index.chunks)} chunks."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
def delete_note(name: Annotated[str, Field(description="e.g. notes/lab-5-room-change.md")]) -> str:
    """Delete a note that was added with add_note. Handbook documents cannot be deleted."""
    global index
    path = NOTES_DIR / Path(name).name       # Path(...).name drops any directory part
    if not name.startswith("notes/") or not path.is_file():
        raise ToolError(f"No note {name!r}. Only names starting with notes/ can be deleted.")
    path.unlink()
    index = VectorIndex.build(all_documents())
    log(f"deleted {path.name}")
    return f"Deleted {name}."


# -------------------------------------------------------------- resources
@mcp.resource("handbook://{name}", mime_type="text/markdown")
def handbook_document(name: str) -> str:
    """A handbook document by file name, e.g. handbook://exams.md"""
    docs = load_documents(HANDBOOK_DIR)
    if name not in docs:
        raise ValueError(f"unknown document {name}")
    return docs[name]


# ---------------------------------------------------------------- prompts
@mcp.prompt()
def ask_handbook(question: str) -> str:
    """Answer a course question from the handbook, with citations."""
    return (
        "You are the APS-404 teaching assistant.\n"
        "1. Call search_handbook (more than once if needed).\n"
        "2. Answer ONLY from the returned passages, citing ids like [exams.md#1].\n"
        "3. If the passages do not answer it, say you don't know.\n\n"
        f"Question: {question}"
    )


if __name__ == "__main__":
    # stdio (default): the host starts this file as a child process -- local use.
    # --http [port]  : a long-running web service at http://127.0.0.1:<port>/mcp -- remote use.
    if "--http" in sys.argv:
        i = sys.argv.index("--http")
        port = int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 8000
        log(f"Streamable HTTP on http://127.0.0.1:{port}/mcp")
        mcp.run("streamable-http", host="127.0.0.1", port=port)
    else:
        mcp.run()
