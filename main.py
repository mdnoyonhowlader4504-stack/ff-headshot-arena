import flet as ft
import random
import asyncio

async def main(page: ft.Page):
    page.title = "FF Headshot Arena"
    page.bgcolor = "#090D16"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 6

    state = {
        "score": 0,
        "combo": 0,
        "headshots": 0,
        "level": 1,
        "enemy_x": 190.0,
        "enemy_dir": 1,
        "aim_x": 205.0,
        "aim_y": 105.0,
        "sensi": 1.6,
        "running": True,
    }

    score_txt = ft.Text("SCORE: 0", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_400)
    hs_txt = ft.Text("HS: 0 | STREAK: x0", size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_400)
    level_txt = ft.Text("LVL 1", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.CYAN_300)
    hit_popup = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500, left=140, top=10, opacity=0)

    enemy_head = ft.Container(
        width=30,
        height=30,
        border_radius=15,
        bgcolor="#FF2A2A",
        border=ft.border.all(2, ft.Colors.YELLOW_300),
        content=ft.Icon(ft.Icons.PERSON, size=18, color=ft.Colors.WHITE),
        alignment=ft.alignment.center,
    )
    enemy_body = ft.Container(
        width=42,
        height=50,
        border_radius=8,
        bgcolor="#1E293B",
        border=ft.border.all(2, "#64748B"),
        content=ft.Text("BOT", size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE70),
        alignment=ft.alignment.center,
    )

    enemy_unit = ft.Column(
        [enemy_head, enemy_body],
        spacing=1,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        left=state["enemy_x"],
        top=50,
    )

    crosshair = ft.Container(
        width=28,
        height=28,
        border_radius=14,
        border=ft.border.all(2, ft.Colors.RED_ACCENT_400),
        content=ft.Container(width=6, height=6, border_radius=3, bgcolor=ft.Colors.RED_500),
        alignment=ft.alignment.center,
        left=state["aim_x"],
        top=state["aim_y"],
    )

    arena = ft.Container(
        width=420,
        height=210,
        bgcolor="#111827",
        border_radius=12,
        border=ft.border.all(2, "#1F2937"),
        content=ft.Stack([
            ft.Container(
                content=ft.Text("DRAG RED FIRE BUTTON UP TO HEADSHOT", size=9, color=ft.Colors.WHITE24),
                left=105,
                top=6,
            ),
            enemy_unit,
            crosshair,
            hit_popup,
        ]),
    )

    def reset_aim():
        state["aim_x"] = 195.0
        state["aim_y"] = 115.0
        crosshair.left = state["aim_x"]
        crosshair.top = state["aim_y"]

    def check_hit():
        ex_center = state["enemy_x"] + 21
        ax_center = state["aim_x"] + 14
        ay_center = state["aim_y"] + 14

        if abs(ax_center - ex_center) <= 22 and 45 <= ay_center <= 85:
            state["combo"] += 1
            state["headshots"] += 1
            pts = 100 + (state["combo"] * 15)
            state["score"] += pts
            hit_popup.value = f"RED HEADSHOT! +{pts}"
            hit_popup.color = ft.Colors.RED_400
            hit_popup.opacity = 1
            state["enemy_x"] = float(random.randint(25, 350))
        elif abs(ax_center - ex_center) <= 26 and 86 <= ay_center <= 140:
            state["combo"] = 0
            state["score"] += 30
            hit_popup.value = "BODY +30"
            hit_popup.color = ft.Colors.AMBER_300
            hit_popup.opacity = 1
        else:
            state["combo"] = 0
            hit_popup.value = "MISS!"
            hit_popup.color = ft.Colors.WHITE54
            hit_popup.opacity = 1

        state["level"] = 1 + (state["headshots"] // 5)
        score_txt.value = f"SCORE: {state['score']}"
        hs_txt.value = f"HS: {state['headshots']} | STREAK: x{state['combo']}"
        level_txt.value = f"LVL {state['level']}"

    def on_drag_update(e: ft.DragUpdateEvent):
        state["aim_x"] = max(5.0, min(385.0, state["aim_x"] + (e.delta_x * state["sensi"])))
        state["aim_y"] = max(5.0, min(175.0, state["aim_y"] + (e.delta_y * state["sensi"])))
        crosshair.left = state["aim_x"]
        crosshair.top = state["aim_y"]
        page.update()

    def on_drag_end(e: ft.DragEndEvent):
        check_hit()
        reset_aim()
        page.update()

    def on_tap_fire(e):
        check_hit()
        reset_aim()
        page.update()

    fire_pad = ft.GestureDetector(
        on_pan_update=on_drag_update,
        on_pan_end=on_drag_end,
        on_tap=on_tap_fire,
        content=ft.Container(
            width=96,
            height=96,
            border_radius=48,
            bgcolor="#DC2626",
            border=ft.border.all(4, "#FCA5A5"),
            content=ft.Column([
                ft.Icon(ft.Icons.GPS_FIXED, size=28, color=ft.Colors.WHITE),
                ft.Text("FIRE / DRAG", size=9, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
            alignment=ft.alignment.center,
        ),
    )

    def change_sensi(e):
        state["sensi"] = e.control.value / 100.0
        sensi_label.value = f"Drag Sensi: {int(e.control.value)}"
        page.update()

    sensi_label = ft.Text("Drag Sensi: 160", size=12, color=ft.Colors.GREEN_300)
    sensi_slider = ft.Slider(min=100, max=200, value=160, width=140, active_color=ft.Colors.ORANGE_500, on_change=change_sensi)

    left_controls = ft.Column([
        score_txt,
        hs_txt,
        level_txt,
        ft.Divider(height=6, color=ft.Colors.WHITE12),
        sensi_label,
        sensi_slider,
    ], spacing=3, alignment=ft.MainAxisAlignment.CENTER)

    branding_bar = ft.Container(
        content=ft.Text(
            "MADE IN BANGLADESH  |  Manufactured by MD Hossain Howlader",
            size=11,
            weight=ft.FontWeight.BOLD,
            color=ft.Colors.GREEN_ACCENT_400,
        ),
        alignment=ft.alignment.center,
    )

    page.add(
        ft.Column([
            ft.Row([
                left_controls,
                arena,
                fire_pad,
            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY, vertical_alignment=ft.CrossAxisAlignment.CENTER, expand=True),
            branding_bar,
        ], expand=True, spacing=2)
    )

    while state["running"]:
        speed = 3.5 + (state["level"] * 1.0)
        state["enemy_x"] += speed * state["enemy_dir"]
        if state["enemy_x"] >= 355:
            state["enemy_x"] = 355
            state["enemy_dir"] = -1
        elif state["enemy_x"] <= 15:
            state["enemy_x"] = 15
            state["enemy_dir"] = 1

        enemy_unit.left = state["enemy_x"]
        if hit_popup.opacity > 0:
            hit_popup.opacity = max(0, hit_popup.opacity - 0.15)
        page.update()
        await asyncio.sleep(0.05)

ft.app(target=main)
