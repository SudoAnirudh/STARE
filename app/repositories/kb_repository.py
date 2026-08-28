import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional
from app.config import settings


@dataclass
class KBChunk:
    chunk_id: str
    doc_title: str
    relative_path: str
    heading: str
    content: str
    full_text: str  # combined title + heading + content for searching


class KBRepository:

    def __init__(self, kb_dir: Optional[Path] = None):
        self.kb_dir = kb_dir or settings.kb_dir
        self._chunks: List[KBChunk] = []
        self.load()

    def load(self) -> None:
        self._chunks = []
        if not self.kb_dir.exists():
            return

        md_files = sorted(list(self.kb_dir.rglob("*.md")))
        for file_path in md_files:
            rel_path = str(file_path.relative_to(self.kb_dir))
            self._parse_file(file_path, rel_path)

    def _parse_file(self, file_path: Path, rel_path: str) -> None:
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception:
            return

        lines = content.splitlines()
        doc_title = file_path.stem.replace("-", " ").title()

        # Extract top header # Title if present
        for line in lines:
            if line.startswith("# "):
                doc_title = line[2:].strip()
                break

        # Split document by --- horizontal rules first, then section headers
        sections = re.split(r"\n\s*---\s*\n", content)
        chunk_idx = 0

        for section_idx, sec in enumerate(sections):
            sec_strip = sec.strip()
            if not sec_strip:
                continue

            # Check for headings inside section
            sub_blocks = re.split(r"\n(?=#{2,3}\s+)", sec_strip)
            for sub in sub_blocks:
                sub_clean = sub.strip()
                if not sub_clean:
                    continue

                heading = "General"
                match_h = re.match(r"^(#{2,3}\s+)([^\n]+)", sub_clean)
                if match_h:
                    heading = match_h.group(2).strip()

                chunk_id = f"{rel_path}#{chunk_idx}"
                chunk_idx += 1

                full_text = f"Document: {doc_title}\nPath: {rel_path}\nHeading: {heading}\n\n{sub_clean}"

                self._chunks.append(
                    KBChunk(
                        chunk_id=chunk_id,
                        doc_title=doc_title,
                        relative_path=rel_path,
                        heading=heading,
                        content=sub_clean,
                        full_text=full_text,
                    )
                )

    def get_all_chunks(self) -> List[KBChunk]:
        return list(self._chunks)
