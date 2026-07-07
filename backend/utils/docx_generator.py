from pathlib import Path
from docx import Document
from docx.shared import RGBColor
from docx.enum.text import WD_COLOR_INDEX

def generate_redlined_docx(
    original_contract: str,
    counter_proposals: list,
    session_id: str,
) -> str:
    """Generate a Word doc showing original with strikethrough + proposed changes."""
    output_dir = Path("data/outputs")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / f"redlined_{session_id}.docx"

    doc = Document()
    doc.add_heading("Redlined Contract (ContractLens)", level=0)
    doc.add_paragraph("Original text shown with strikethrough. Proposed changes in green.\n")

    # Build proposal lookup by original text substring
    proposal_map = {cp["original"].strip(): cp for cp in counter_proposals if cp.get("approved") is not False}

    # Split contract into paragraphs
    for para_text in original_contract.split("\n"):
        if not para_text.strip():
            doc.add_paragraph("")
            continue
        p = doc.add_paragraph()
        matched = None
        for original_key in proposal_map:
            if original_key[:50] in para_text or para_text[:50] in original_key:
                matched = proposal_map[original_key]
                break
        if matched:
            # Original with strikethrough
            run_orig = p.add_run(para_text)
            run_orig.font.strike = True
            run_orig.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
            # Proposed replacement
            p2 = doc.add_paragraph()
            run_new = p2.add_run(f"  ↳ PROPOSED: {matched['proposed']}")
            run_new.font.color.rgb = RGBColor(0x00, 0x80, 0x00)
            run_new.bold = True
        else:
            p.add_run(para_text)

    doc.save(str(output_path))
    return str(output_path)