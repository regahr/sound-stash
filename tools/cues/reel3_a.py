"""Effects for a 30 s product film (an AI tutor app, one continuous camera move), first take.
Times are on the action in the video frames, checked frame by frame, not on the storyboard table.
Tuple: (film time s, sound, gain dB, pan, trim s, fade s, duck priority H/C/F/None, highpass Hz, note). See README.md."""

LENGTH = 30.0

SPLIT = 25.033               # the card splits: first moved frame is 751 (25.033 s). The storyboard table said 25.20.

CUES = [
    (0.00, 'r3_room', 0, 0.0, None, 1.2, None, 40, 'room air 0-30, fuller 0-0.9 while the door opens, then 4 dB down'),
    (0.00, 'r3_door_air', 1, 0.0, None, 0.2, None, 120, 'door opens: low-mid air slide, peaks 0.6 (door motion peaks 0.6-0.8), gone by 0.85'),
    (1.58, 'r3_typing', 2, -0.08, None, 0.15, 'C', 150, 'MacBook typing 1.6-3.8, soft, nothing above about 6 kHz'),
    (4.50, 'r3_click_send', 0, 0.12, None, 0.06, 'C', 200, 'Send click; the message starts to rise on the next frames (4.57)'),
    (4.55, 'r3_air_brush', 0, 0.0, None, 0.25, None, 150, 'message rises: short soft air brush 4.55-5.13'),
    (7.80, 'r3_pencil', -2, -0.05, None, 0.3, 'C', 180, 'signature: pencil line as the bucket draws 7.8-10.77 (left wall, floor, right wall)'),
    (10.42, 'r3_tap_1', 4, 0.18, None, 0.12, None, 90, 'request takes a token: token meets the request at 10.42'),
    (11.98, 'r3_tap_2', 4, 0.18, None, 0.12, None, 90, 'second take: contact 11.98'),
    (13.18, 'r3_tap_3', 4, 0.18, None, 0.12, None, 90, 'third take: contact 13.18'),
    (13.98, 'r3_tick_roll', 1, 0.12, None, 0.05, 'C', 400, 'drain: 13 ticks falling in pitch 13.98-14.63, accents as tokens leave 14.07/14.28/14.50/14.62'),
    (14.50, 'r3_pop_1', 2, 0.30, None, 0.07, None, 160, 'amber request 1 lands in its slot (frame 435)'),
    (14.63, 'r3_pop_2', 2, 0.30, None, 0.07, None, 160, 'amber request 2 (frame 439)'),
    (14.75, 'r3_pop_3', 2, 0.30, None, 0.07, None, 160, 'amber request 3 (frames 442-443)'),
    (14.87, 'r3_pop_4', 2, 0.30, None, 0.07, None, 160, 'amber request 4 (frame 446)'),
    (15.62, 'r3_tap_4', 3, 0.20, None, 0.12, None, 90, 'first waiting request gets its token: token lands 15.40, reaches the request 15.62'),
    (17.42, 'r3_air_out', 0, 0.35, None, 0.12, None, 90, 'turned away: request goes grey 17.40-17.47, slides out by 17.87; soft air sliding down'),
    (18.76, 'r3_clink', 1, -0.05, None, 0.25, None, 250, 'one token lands on the bucket floor (frame 563)'),
    (18.60, 'r3_slide_whoosh', 0, 0.0, None, 0.4, None, 80, 'camera slides to the saved chats 18.6-21.2, peak 19.8'),
    (22.50, 'r3_click_new', 1, -0.15, None, 0.06, 'C', 200, 'New chat click: the button dips on frame 675 (22.50)'),
    (22.65, 'r3_paper', 0, 0.0, None, 0.12, None, 300, 'new chat card opens 22.65-23.05, then near silence while it shrinks into the mark'),
    (SPLIT, 'r3_snap', 1, 0.0, None, 0.05, None, 250, 'the split: one clean snap, no shimmer, on the first moved frame; nothing after it but room air'),
]
