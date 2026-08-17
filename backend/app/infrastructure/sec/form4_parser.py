from datetime import date
from xml.etree import ElementTree

from app.domain.entities import InsiderTrade, TradeType


def _text(node: ElementTree.Element, path: str, default: str = "") -> str:
    found = node.find(path)
    return (found.text or default).strip() if found is not None else default


def parse_form4(xml: str, filing_url: str) -> list[InsiderTrade]:
    root = ElementTree.fromstring(xml)
    for element in root.iter():
        if "}" in element.tag:
            element.tag = element.tag.split("}", 1)[1]
    owner = _text(root, ".//reportingOwnerId/rptOwnerName", "Undisclosed insider")
    relationship = root.find(".//reportingOwnerRelationship")
    title = _text(relationship, "officerTitle") if relationship is not None else ""
    if not title and relationship is not None:
        title = "Director" if _text(relationship, "isDirector") == "1" else "Officer / owner"
    planned = "10b5-1" in xml.lower()
    trades: list[InsiderTrade] = []
    for transaction in root.findall(".//nonDerivativeTransaction"):
        code = _text(transaction, ".//transactionCode")
        if code not in {"P", "S"}:
            continue
        shares = float(_text(transaction, ".//transactionShares/value", "0").replace(",", ""))
        price_text = _text(transaction, ".//transactionPricePerShare/value")
        post_text = _text(transaction, ".//sharesOwnedFollowingTransaction/value")
        price = float(price_text.replace(",", "")) if price_text else None
        post = float(post_text.replace(",", "")) if post_text else None
        trade_type = TradeType.BUY if code == "P" else TradeType.SELL
        position_before = None if post is None else post - shares if trade_type is TradeType.BUY else post + shares
        trades.append(InsiderTrade(
            owner=owner, title=title or "Officer / owner",
            date=date.fromisoformat(_text(transaction, ".//transactionDate/value")),
            type=trade_type, shares=shares, price=price, value=shares * price if price is not None else None,
            position_share=shares / position_before * 100 if position_before and position_before > 0 else None,
            planned=planned, filing_url=filing_url,
        ))
    return trades
