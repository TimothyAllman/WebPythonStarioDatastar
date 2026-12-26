from stario import h


def HtmlScoreboard(snapshot: dict) -> list:
    rows = []
    for index, player in enumerate(snapshot["players"], start=1):
        classes = "grid min-h-[46px] grid-cols-[25px_8px_1fr_auto] items-center gap-[7px] border border-transparent px-2 py-[7px] text-[11px] text-[#91a2a5]"
        if player["id"] == snapshot["you"]:
            classes += " border-[rgba(94,231,255,0.23)] bg-[rgba(94,231,255,0.055)] text-[#e9fbff]"
        if not player["alive"]:
            classes += " opacity-40"
        rows.append(
            h.Div(
                {"class": classes},
                h.Span({"class": "text-[9px] text-[#53666a]"}, str(index).zfill(2)),
                h.Span(
                    {
                        "class": "h-[7px] w-[7px] rounded-full shadow-[0_0_8px_var(--rider)]",
                        "style": f"--rider:{player['color']};background:var(--rider)",
                    }
                ),
                h.Span(
                    {"class": "overflow-hidden text-ellipsis whitespace-nowrap tracking-[0.06em]"},
                    player["name"],
                ),
                h.Strong({"class": "text-xs text-[#e9fbff]"}, str(player["score"])),
            )
        )
    return rows
