from stario import h
from stario.markup.types import HtmlElement

from laserbikes.features.board.HtmlHeadModule import HtmlHead
from laserbikes.features.board.HtmlLogoModule import HtmlLogo


def HtmlGameOverPage(room_id: str = "", bike_id: str = "") -> HtmlElement:
    has_room = bool(room_id and bike_id)
    respawn_url = f"/respawn?room={room_id}&bike={bike_id}"
    lobby_url = f"/leave?room={room_id}&bike={bike_id}" if has_room else "/"

    return h.HtmlDocument(
        HtmlHead(),
        h.Body(
            {"class": "min-h-screen bg-[#050709] font-sans text-[#e9fbff] antialiased"},
            h.Main(
                {
                    "class": "relative isolate grid min-h-screen place-items-center overflow-hidden bg-[radial-gradient(ellipse_at_50%_18%,rgba(176,44,60,0.22),transparent_34rem),radial-gradient(ellipse_at_15%_85%,rgba(35,110,125,0.08),transparent_28rem),#050709] px-4 py-8",
                },
                h.Div(
                    {
                        "aria-hidden": "true",
                        "class": "pointer-events-none absolute inset-0 opacity-40 [background-image:linear-gradient(rgba(255,107,122,0.04)_1px,transparent_1px),linear-gradient(90deg,rgba(255,107,122,0.04)_1px,transparent_1px)] [background-size:44px_44px] [mask-image:radial-gradient(ellipse_at_center,#000_10%,transparent_76%)]",
                    }
                ),
                h.Div(
                    {
                        "class": "relative z-10 w-full max-w-[420px] border border-[rgba(255,107,122,0.28)] bg-[linear-gradient(150deg,rgba(25,13,17,0.97),rgba(8,7,10,0.98)_62%)] p-8 text-center shadow-[0_28px_90px_rgba(0,0,0,0.64),0_0_70px_rgba(255,70,90,0.1),inset_0_0_45px_rgba(255,107,122,0.025)] backdrop-blur-xl sm:p-12",
                    },
                    h.Div(
                        {
                            "aria-hidden": "true",
                            "class": "absolute inset-x-8 top-0 h-px bg-gradient-to-r from-transparent via-rose-400/80 to-transparent",
                        }
                    ),
                    h.Div(
                        {"class": "mb-10 flex items-center justify-center gap-3 tracking-[0.13em]"},
                        h.Span(
                            {
                                "class": "grid h-12 w-12 place-items-center border border-rose-400/40 bg-rose-400/5 text-[26px] text-rose-400 drop-shadow-[0_0_10px_#ff6b7a]"
                            },
                            HtmlLogo(),
                        ),
                        h.Div(
                            {"class": "flex flex-col leading-[0.9]"},
                            h.Strong({"class": "text-[19px]"}, "LASER"),
                            h.Span(
                                {"class": "mt-[7px] text-[10px] tracking-[0.42em] text-[#899ba0]"},
                                "BIKES",
                            ),
                        ),
                    ),
                    h.P(
                        {
                            "class": "mb-3 flex items-center justify-center gap-2 text-[9px] font-extrabold tracking-[0.28em] text-rose-400"
                        },
                        h.Span(
                            {"class": "h-[5px] w-[5px] rounded-full bg-rose-400 shadow-[0_0_10px_#ff6b7a]"}
                        ),
                        "SIGNAL LOST",
                    ),
                    h.H1(
                        {
                            "class": "mb-4 text-[clamp(34px,7vw,50px)] font-black leading-none tracking-[0.12em] text-[#e9fbff] drop-shadow-[0_0_30px_rgba(255,107,122,0.2)]"
                        },
                        "GAME OVER",
                    ),
                    h.P(
                        {"class": "mb-7 text-[13px] leading-7 text-[#a7b6b9]"},
                        "The grid took you out. Ready for another run?",
                    ),
                    h.Div(
                        {"class": "grid gap-3"},
                        *(
                            [
                                h.A(
                                    {
                                        "class": "flex h-[52px] w-full items-center justify-center border border-cyan-300 bg-cyan-300 text-xs font-black tracking-[0.24em] text-[#071013] shadow-[0_0_28px_rgba(94,231,255,0.22)] transition hover:-translate-y-0.5 hover:bg-cyan-200 hover:shadow-[0_8px_32px_rgba(94,231,255,0.3)] active:translate-y-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-cyan-300",
                                        "href": respawn_url,
                                    },
                                    "RESPAWN",
                                ),
                                h.P(
                                    {"class": "-mt-1 text-[10px] tracking-wide text-[#71878a]"},
                                    "Respawning resets your score to zero.",
                                ),
                            ]
                            if has_room
                            else []
                        ),
                        h.A(
                            {
                                "class": "flex h-[52px] w-full items-center justify-center border border-rose-400 bg-rose-400 text-xs font-black tracking-[0.24em] text-[#16090b] shadow-[0_0_28px_rgba(255,107,122,0.22)] transition hover:-translate-y-0.5 hover:bg-rose-300 hover:shadow-[0_8px_32px_rgba(255,107,122,0.3)] active:translate-y-0 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-rose-300",
                                "href": lobby_url,
                            },
                            "BACK TO LOBBY",
                        ),
                    ),
                ),
            ),
        ),
    )
