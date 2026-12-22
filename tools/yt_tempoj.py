"""Точное время публикации роликов — для uploadDate в VideoObject: Google хочет дату со временем и часовым поясом.

Новый ролик — новая строка. Время — из «uploadDate» в HTML страницы youtube.com/watch?v=ID.
"""
import sys

TEMPOJ = {
    "GRgvkIzwz24": "2026-11-25T11:26:55-08:00",  # partio 1
    "OSfVvtXZ79w": "2026-11-25T14:23:00-08:00",  # partio 2
    "6N_9BGvNRbo": "2026-11-28T13:35:38-08:00",  # partio 3
    "XrhuFo64zpA": "2026-11-29T16:20:36-08:00",  # partio 4
    "JOZsKVyJYiw": "2026-11-30T08:30:20-08:00",  # partio 5
    "nIhYQoqAYzQ": "2026-12-01T05:25:01-08:00",  # partio 6
    "JEuAHg0xZP0": "2026-12-04T00:43:08-08:00",  # partio 7
    "o9x5g6aSncQ": "2026-12-04T15:29:40-08:00",  # partio 8
    "GdnnqYhENz8": "2026-12-06T09:30:10-08:00",  # partio 9
    "Xwwl8LirTe4": "2026-12-07T10:35:46-08:00",  # partio 10
    "6ZxGHwHEd8w": "2026-12-08T10:16:27-08:00",  # partio 11
    "N1Ka-xrkqsU": "2026-12-09T15:36:17-08:00",  # partio 12
    "W8ZSs7pdoUY": "2026-12-12T06:57:14-08:00",  # partio 13
    "cTXHgOLg3dk": "2026-12-20T13:35:41-08:00",  # semajno 2026-51
}


def alsxuta_tempo(video_id, dato):
    """Время публикации ролика; если его нет в TEMPOJ — только дата (как раньше) и предупреждение."""
    if video_id not in TEMPOJ:
        print(f"averto: {video_id} mankas en tools/yt_tempoj.py — uploadDate sen horo", file=sys.stderr)
    return TEMPOJ.get(video_id, dato)
