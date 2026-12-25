#!/usr/bin/env python3
"""Export the local card-attributes HTML as CSV files and an Excel workbook."""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo


DEFAULT_INPUT = Path("data/card-attributes.html")
DEFAULT_OUTPUT_DIR = Path("data")
COST_RE = re.compile(r"^Cost\s+(-?\d+|\*)(?:\s+XP\s+(-?\d+|\*))?$")
KEYWORD_RE = re.compile(r"(?:^|[.!?])\s*([A-Z][A-Za-z0-9 /'’\-]*?):")

CARD_CSV_FIELDS = [
    "deck_card_id",
    "card_name",
    "card_game_version",
    "card_cost",
    "card_xp",
    "card_type",
    "card_effect_text",
    "card_keywords",
    "card_cost_is_variable",
    "card_xp_is_variable",
]
TRAINER_CSV_FIELDS = [
    "trainer_id",
    "trainer_name",
    "trainer_game_version",
    "trainer_effect",
]

WORKBOOK_CARD_FIELDS = [
    "deck_card_id",
    "card_name",
    "card_game_version",
    "card_cost",
    "card_xp",
    "card_type",
    "card_effect_text",
    "card_keywords",
    "card_cost_is_variable",
    "card_xp_is_variable",
]


def normalize_text(value: str) -> str:
    return " ".join(value.split())


class CardLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.records: list[dict[str, Any]] = []
        self.current: dict[str, Any] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        card_id = dict(attrs).get("data-card-id")
        if card_id is None:
            return
        if self.current is not None:
            raise ValueError(f"Nested card link encountered before {self.current['card_id']} closed.")
        self.current = {"card_id": card_id, "texts": []}

    def handle_data(self, data: str) -> None:
        if self.current is None:
            return
        text = normalize_text(data)
        if text:
            self.current["texts"].append(text)

    def handle_endtag(self, tag: str) -> None:
        if tag != "a" or self.current is None:
            return
        self.records.append(self.current)
        self.current = None


def effect_text_after_label(texts: list[str]) -> str:
    for index, text in enumerate(texts):
        if text == "Effect:":
            return normalize_text(" ".join(texts[index + 1 :]))
        if text.startswith("Effect:"):
            return normalize_text(" ".join([text[len("Effect:") :], *texts[index + 1 :]]))
    return ""


def parse_cost(texts: list[str], card_id: str) -> tuple[int | None, int | None, bool, bool]:
    cost_text = next((text for text in texts if text.startswith("Cost ")), "")
    if not cost_text:
        return None, None, False, False

    match = COST_RE.fullmatch(cost_text)
    if match is None:
        raise ValueError(f"{card_id}: unrecognized cost/XP text {cost_text!r}")

    raw_cost, raw_xp = match.groups()
    cost_is_variable = raw_cost == "*"
    xp_is_variable = raw_xp == "*"
    cost = None if raw_cost == "*" else int(raw_cost)
    xp = None if raw_xp in (None, "*") else int(raw_xp)
    return cost, xp, cost_is_variable, xp_is_variable


def parse_records(raw_records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    cards: list[dict[str, Any]] = []
    trainers: list[dict[str, Any]] = []

    for raw in raw_records:
        card_id = raw["card_id"]
        texts: list[str] = raw["texts"]
        if len(texts) < 2:
            raise ValueError(f"{card_id}: expected card name and game version, got {texts!r}")

        name, version = texts[:2]
        effect = effect_text_after_label(texts)
        cost_index = next(
            (index for index, text in enumerate(texts) if text.startswith("Cost ")), None
        )
        effect_index = next(
            (index for index, text in enumerate(texts) if text == "Effect:" or text.startswith("Effect:")),
            len(texts),
        )
        type_start = cost_index + 1 if cost_index is not None else 2
        type_texts = texts[type_start:effect_index]
        card_type = normalize_text(" ".join(type_texts))

        if card_type == "Trainer":
            trainers.append(
                {
                    "trainer_id": card_id,
                    "trainer_name": name,
                    "trainer_game_version": version,
                    "trainer_effect": effect,
                }
            )
            continue

        cost, xp, cost_is_variable, xp_is_variable = parse_cost(texts, card_id)
        keywords = list(dict.fromkeys(match.group(1).strip() for match in KEYWORD_RE.finditer(effect)))
        cards.append(
            {
                "deck_card_id": card_id,
                "card_name": name,
                "card_game_version": version,
                "card_cost": cost,
                "card_xp": xp,
                "card_type": card_type,
                "card_effect_text": effect,
                "card_keywords": keywords,
                "card_cost_is_variable": cost_is_variable,
                "card_xp_is_variable": xp_is_variable,
            }
        )

    if not cards and not trainers:
        raise ValueError("No card links with data-card-id attributes were found.")

    return cards, trainers


def csv_card_row(card: dict[str, Any]) -> dict[str, Any]:
    row = {field: card.get(field) for field in CARD_CSV_FIELDS}
    row["card_keywords"] = "; ".join(card["card_keywords"])
    return row


def write_csv(path: Path, fields: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def format_bucket(value: int | None, is_variable: bool) -> int | str:
    if value is not None:
        return value
    return "Variable" if is_variable else "Missing"


def formula_sheet(
    workbook: Workbook,
    title: str,
    headers: list[str],
    rows: list[list[Any]],
    table_name: str | None = None,
) -> Any:
    sheet = workbook.create_sheet(title)
    sheet.append(headers)
    sheet["A1"].comment = Comment(
        "Formula-driven pivot-style summary. The formulas recalculate in Excel; "
        "openpyxl does not create interactive native Excel PivotTable objects.",
        "OpenAI",
    )
    for row in rows:
        sheet.append(row)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    sheet.row_dimensions[1].height = 30

    for column_cells in sheet.columns:
        column_letter = column_cells[0].column_letter
        max_width = max((len(str(cell.value or "")) for cell in column_cells), default=10)
        sheet.column_dimensions[column_letter].width = min(max(max_width + 2, 12), 48)

    if table_name and sheet.max_row > 1:
        table = Table(displayName=table_name, ref=sheet.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        sheet.add_table(table)
    return sheet


def write_data_sheet(
    workbook: Workbook,
    title: str,
    headers: list[str],
    rows: list[dict[str, Any]],
    table_name: str,
) -> Any:
    sheet = workbook.create_sheet(title)
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(field) for field in headers])
    sheet.freeze_panes = "A2"

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    sheet.row_dimensions[1].height = 30

    for column_cells in sheet.columns:
        letter = column_cells[0].column_letter
        max_width = max((len(str(cell.value or "")) for cell in column_cells), default=10)
        sheet.column_dimensions[letter].width = min(max(max_width + 2, 12), 48)
    if title == "card_data":
        sheet.column_dimensions["G"].width = max(sheet.column_dimensions["G"].width or 0, 56)

    if sheet.max_row > 1:
        table = Table(displayName=table_name, ref=sheet.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        sheet.add_table(table)
    return sheet


def excel_column_name(column_index: int) -> str:
    result = ""
    while column_index:
        column_index, remainder = divmod(column_index - 1, 26)
        result = chr(65 + remainder) + result
    return result


def make_workbook(path: Path, cards: list[dict[str, Any]], trainers: list[dict[str, Any]]) -> None:
    workbook = Workbook()
    workbook.remove(workbook.active)

    card_rows = []
    for card in cards:
        row = dict(card)
        row["card_keywords"] = "|" + "|".join(card["card_keywords"]) + "|"
        card_rows.append(row)
    card_sheet = write_data_sheet(
        workbook, "card_data", WORKBOOK_CARD_FIELDS, card_rows, "CardData"
    )
    if card_sheet.max_row > 1:
        card_sheet["H1"].comment = Comment(
            "Pipe-delimited keyword markers are used by the by_keyword formula summary.",
            "OpenAI",
        )

    write_data_sheet(
        workbook,
        "trainer_data",
        TRAINER_CSV_FIELDS,
        trainers,
        "TrainerData",
    )

    versions = sorted(
        {card["card_game_version"] for card in cards}
        | {trainer["trainer_game_version"] for trainer in trainers}
    )
    types = sorted({card["card_type"] or "(no type)" for card in cards}, key=str.casefold)
    keywords = sorted(
        {keyword for card in cards for keyword in card["card_keywords"]}, key=str.casefold
    )
    cost_buckets = sorted({card["card_cost"] for card in cards if card["card_cost"] is not None})
    if any(card["card_cost_is_variable"] for card in cards):
        cost_buckets.append("Variable")
    if any(card["card_cost"] is None and not card["card_cost_is_variable"] for card in cards):
        cost_buckets.append("Missing")
    xp_buckets = sorted({card["card_xp"] for card in cards if card["card_xp"] is not None})
    if any(card["card_xp_is_variable"] for card in cards):
        xp_buckets.append("Variable")
    if any(card["card_xp"] is None and not card["card_xp_is_variable"] for card in cards):
        xp_buckets.append("Missing")

    card_last = max(card_sheet.max_row, 2)
    trainer_last = max(len(trainers) + 1, 2)
    card_version_range = f"'card_data'!$C$2:$C${card_last}"
    card_cost_range = f"'card_data'!$D$2:$D${card_last}"
    card_xp_range = f"'card_data'!$E$2:$E${card_last}"
    card_type_range = f"'card_data'!$F$2:$F${card_last}"
    card_keywords_range = f"'card_data'!$H$2:$H${card_last}"
    card_cost_variable_range = f"'card_data'!$I$2:$I${card_last}"
    card_xp_variable_range = f"'card_data'!$J$2:$J${card_last}"
    trainer_version_range = f"'trainer_data'!$C$2:$C${trainer_last}"

    version_headers = ["Game version", "Cards", "Trainers", "Average cost", "Average XP", "Variable XP", "Negative XP"]
    version_rows = []
    for row_number, version in enumerate(versions, 2):
        version_rows.append(
            [
                version,
                f"=COUNTIF({card_version_range},A{row_number})",
                f"=COUNTIF({trainer_version_range},A{row_number})",
                f"=IFERROR(AVERAGEIF({card_version_range},A{row_number},{card_cost_range}),0)",
                f"=IFERROR(AVERAGEIF({card_version_range},A{row_number},{card_xp_range}),0)",
                f'=COUNTIFS({card_version_range},A{row_number},{card_xp_variable_range},TRUE)',
                f'=COUNTIFS({card_version_range},A{row_number},{card_xp_range},"<0")',
            ]
        )
    formula_sheet(workbook, "by_game_version", version_headers, version_rows, "ByGameVersion")

    type_headers = ["Card type", "Total", *versions]
    type_rows = []
    for row_number, card_type in enumerate(types, 2):
        criterion = '""' if card_type == "(no type)" else f"A{row_number}"
        total_formula = f"=COUNTIF({card_type_range},{criterion})"
        version_formulas = [
            f'=COUNTIFS({card_type_range},{criterion},{card_version_range},{excel_column_name(index + 3)}$1)'
            for index, _ in enumerate(versions)
        ]
        type_rows.append([card_type, total_formula, *version_formulas])
    formula_sheet(workbook, "by_card_type", type_headers, type_rows, "ByCardType")

    def bucket_rows(
        buckets: list[int | str],
        field_range: str,
        variable_range: str,
        dimension_name: str,
        table_name: str,
    ) -> None:
        headers = [dimension_name, "Total", *versions]
        rows = []
        for row_number, bucket in enumerate(buckets, 2):
            if bucket == "Variable":
                predicate = f'{variable_range},TRUE'
            elif bucket == "Missing":
                predicate = f'{field_range},"",{variable_range},FALSE'
            else:
                predicate = f'{field_range},$A{row_number}'
            total = f"=COUNTIFS({predicate})"
            by_version = []
            for column_index, _ in enumerate(versions, 3):
                version_cell = f"{excel_column_name(column_index)}$1"
                by_version.append(f"=COUNTIFS({predicate},{card_version_range},{version_cell})")
            rows.append([bucket, total, *by_version])
        formula_sheet(workbook, table_name, headers, rows, "Pivot" + table_name.title().replace("_", ""))

    bucket_rows(cost_buckets, card_cost_range, card_cost_variable_range, "Cost", "by_cost")
    bucket_rows(xp_buckets, card_xp_range, card_xp_variable_range, "XP", "by_xp")

    keyword_headers = ["Keyword", "Total", *versions]
    keyword_rows = []
    for row_number, keyword in enumerate(keywords, 2):
        keyword_rows.append(
            [
                keyword,
                f'=COUNTIF({card_keywords_range},"*|"&A{row_number}&"|*")',
                *[
                    f'=COUNTIFS({card_keywords_range},"*|"&A{row_number}&"|*",'
                    f"{card_version_range},{excel_column_name(index + 3)}$1)"
                    for index, _ in enumerate(versions)
                ],
            ]
        )
    formula_sheet(workbook, "by_keyword", keyword_headers, keyword_rows, "ByKeyword")

    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True
    workbook.calculation.calcMode = "auto"
    workbook.properties.title = "Card and Trainer Data Analysis"
    workbook.properties.subject = (
        "Parsed from local card-attributes HTML; summary sheets use Excel formulas."
    )
    workbook.save(path)


def bucket_counter(cards: list[dict[str, Any]], field: str, variable_field: str) -> Counter[Any]:
    counts: Counter[Any] = Counter()
    for card in cards:
        counts[format_bucket(card[field], card[variable_field])] += 1
    return counts


def sorted_buckets(counts: Counter[Any]) -> dict[Any, int]:
    return dict(
        sorted(
            counts.items(),
            key=lambda item: (0, item[0]) if isinstance(item[0], int) else (1, str(item[0])),
        )
    )


def print_summary(cards: list[dict[str, Any]], trainers: list[dict[str, Any]]) -> None:
    cards_by_version: dict[str, list[dict[str, Any]]] = defaultdict(list)
    trainers_by_version: Counter[str] = Counter()
    for card in cards:
        cards_by_version[card["card_game_version"]].append(card)
    for trainer in trainers:
        trainers_by_version[trainer["trainer_game_version"]] += 1

    versions = sorted(set(cards_by_version) | set(trainers_by_version))
    print(f"Parsed {len(cards)} deck cards and {len(trainers)} trainers.")
    print("Summary by game version:")
    for version in versions:
        version_cards = cards_by_version[version]
        types = Counter(card["card_type"] or "(no type)" for card in version_cards)
        costs = bucket_counter(version_cards, "card_cost", "card_cost_is_variable")
        xps = bucket_counter(version_cards, "card_xp", "card_xp_is_variable")
        keyword_counts = Counter(
            keyword for card in version_cards for keyword in set(card["card_keywords"])
        )
        print(
            f"\n{version}: {len(version_cards)} cards; "
            f"{trainers_by_version[version]} trainers"
        )
        print(f"  Card types: {dict(sorted(types.items(), key=lambda item: item[0].casefold()))}")
        print(f"  Cost: {sorted_buckets(costs)}")
        print(f"  XP: {sorted_buckets(xps)}")
        print(
            "  Keywords: "
            + (
                ", ".join(
                    f"{keyword} ({count})"
                    for keyword, count in sorted(
                        keyword_counts.items(), key=lambda item: (-item[1], item[0].casefold())
                    )
                )
                or "(none)"
            )
        )

def main() -> None:
    argument_parser = argparse.ArgumentParser(description=__doc__)
    argument_parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    argument_parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = argument_parser.parse_args()

    parser = CardLinkParser()
    with args.input.open("r", encoding="utf-8") as source:
        parser.feed(source.read())
    if parser.current is not None:
        raise ValueError(f"Unclosed data-card-id link: {parser.current['card_id']}")

    cards, trainers = parse_records(parser.records)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    card_csv_rows = []
    for card in cards:
        row = csv_card_row(card)
        card_csv_rows.append(row)
    write_csv(args.output_dir / "cards.csv", CARD_CSV_FIELDS, card_csv_rows)
    write_csv(
        args.output_dir / "trainers.csv",
        TRAINER_CSV_FIELDS,
        trainers,
    )
    make_workbook(args.output_dir / "card-analysis.xlsx", cards, trainers)
    print_summary(cards, trainers)
    print(f"\nWrote: {args.output_dir / 'cards.csv'}")
    print(f"Wrote: {args.output_dir / 'trainers.csv'}")
    print(f"Wrote: {args.output_dir / 'card-analysis.xlsx'}")


if __name__ == "__main__":
    main()
