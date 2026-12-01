# FORMATTING.md — Supreme Court of India formatting specification

Plain-language formatting reference for `supreme-court-drafting`. SC Registry rejects on minor formatting deviations — verify each setting before filing.

---

## Paper & layout

- **Paper size:** A4 white paper
- **Print:** **one-side only** — SC Rules 2013 mandate

## Typography

- **Font family:** Times New Roman
- **Font size body:** 14 point
- **Font size headings:** 14 point bold
- **Line spacing:** 1.5 lines

## Margins

- **Left (binding side):** 4 cm — mandatory
- **Top / bottom / right:** 2.5 cm

## Page numbers

- Centred at bottom
- Continuous pagination — main petition through annexures through accompanying applications

## Folder colour at filing

- **SLP Civil:** white folder
- **SLP Criminal:** blue folder
- (Per SC Registry direction — verified at the filing counter, not a `.docx` property)

## Section headers

- Major section headers (`## Heading 2`): Spaced uppercase (`S T A T E M E N T   O F   F A C T S`, `Q U E S T I O N S   O F   L A W`, `G R O U N D S`, `M A I N   P R A Y E R`, etc.), bold, underlined, centered, letter-spaced (14 point)
- Sub-headers (`### Heading 3`): Bold, left-aligned, 14 point
- Spacing before heading: 18 pt (Heading 2) / 12 pt (Heading 3) · spacing after heading: 6 pt

## Cause Title block

- Court header (centred, all caps):
  ```
  IN THE SUPREME COURT OF INDIA
  ```
- Jurisdiction line (centred, all caps):
  - `CIVIL APPELLATE JURISDICTION` (SLP Civil, Review of civil judgment)
  - `CRIMINAL APPELLATE JURISDICTION` (SLP Criminal, Review of criminal judgment)
  - `CIVIL ORIGINAL JURISDICTION` (Writ Petition under Article 32 — civil)
  - `CRIMINAL ORIGINAL JURISDICTION` (Writ Petition under Article 32 — habeas corpus / quashing)
- Case number line: `Special Leave Petition (Civil) No. _____ of [Year]` (or as applicable)
- Arising-out-of parenthetical (for SLP/Appeals):
  ```
  (Arising out of impugned judgment / order dated <DD.MM.YYYY> passed by
   the Hon'ble High Court of [State] at [Place] in [Case Type & Number])
  ```

## Annexure marker convention (SC-specific)

- Petitioner's annexures: `ANNEXURE P-1`, `ANNEXURE P-2`, ...
- Respondent's annexures (in Counter-Affidavit / Reply): `ANNEXURE R-1`, `ANNEXURE R-2`, ...
- Collective annexures: `ANNEXURE P-N (COLLY)`
- True-copy markings: each annexure carries `"True copy"` stamp
- Inline marker pattern: `...a true copy whereof is annexed hereto and marked as ANNEXURE P-[N]`
- Consolidated `Annexure Index` at end of petition

## Synopsis + List of Dates (MANDATORY)

- Synopsis: ≤ 3 pages · prefixed to the main petition body OR filed as separate document per Registry direction
- List of Dates: tabular format (NOT narrative prose)
  - Two-column table: Date | Event
  - Begins with the earliest material date; ends with the date of the impugned order

## AOR Certificate (Order XXI Rule 3(1) / Order XXII Rule 2(1) read with Order IV SC Rules 2013 — verbatim)

The AOR Certificate language is recited verbatim:

> Certified that the Special Leave Petition is confined only to the pleadings before the Court / Tribunal whose order is challenged and the other documents relied upon in those proceedings. No additional facts, documents or grounds have been taken therein or relied upon in the Special Leave Petition. It is further certified that the copies of the documents / annexures attached to the Special Leave Petition are necessary to answer the questions of law raised in the Petition or to make out grounds urged in the Special Leave Petition for consideration of this Hon'ble Court.

Placeholder block for AOR name + registration code + signature + date.

## Affidavit verification

- Per Order IX SC Rules 2013 + CPC Order XIX
- Sworn before a Notary / Oath Commissioner in New Delhi or wherever the petitioner is located
- Layout per the affidavit verification baseline in each case-type `format-from-user.md`

## Limitation block (case-type-specific)

- SLP (Civil / Criminal): 90 days from date of impugned order (60 days where certificate of fitness refused)
- Review Petition: 30 days from date of order under review (Order XLVII Rule 1(2) SC Rules 2013)
- Writ under Article 32: no statutory limitation (Tilokchand Motichand line — delay and laches doctrine)
- Transfer Petition: no statutory limitation; computed from cause for transfer
- Curative Petition: no statutory period; filed as ground crystallises post-Review dismissal

## Accompanying applications (case-type-specific)

- Each application repeats own Cause Title + own facts + own prayer + own Affidavit + own AOR Certificate
- Listed in the petition's Index

---

## How to apply these in Microsoft Word / LibreOffice

Same as the indian-hc-drafting FORMATTING.md instructions, with:
- Paper size: A4 (mandatory)
- Line spacing: 1.5 (mandatory)
- One-side print (mandatory)

---

**This is the formatting spec. The `reference.docx` in this folder is a pre-configured binary template. Use either.**
