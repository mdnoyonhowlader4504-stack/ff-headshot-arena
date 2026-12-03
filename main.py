import flet as ft
import random
import asyncio

def main(page: ft.Page):
    page.title = "FF Headshot Arena"
    page.bgcolor = "#0B0F17"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 14

    state = {
        "score": 0,
        "combo": 0,
        "headshots": 0,
        "level": 1,
        "enemy_x": 130.0,
        "enemy_dir": 1,
        "aim_x": 150.0,
        "aim_y": 140.0,
        "sensi": 1.6,
        "running": True,
    }

    score_txt = ft.Text("SCORE: 0", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_400)
    hs_txt = ft.Text("💀 HS: 0 | 🔥 x0", size=14, weight=ft.FontWeight.W_600, color=ft.Colors.RED_400)
    level_txt = ft.Text("LVL 1", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.CYAN_300)

    hit_popup = ft.Text("", size=22, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500, left=110, top=20, opacity=0)

    # Enemy Head & Body inside Arena
    enemy_head = ft.Container(
        width=36,
        height=36,
        border_radius=18,
        bgcolor="#FF3B30",
        border=ft.border.all(2, ft.Colors.YELLOW_300),
        content=ft.Icon(ft.Icons.GHOST, size=20, color=ft.Colors.WHITE),
        alignment=ft.alignment.center,
    )
    enemy_body = ft.Container(
        width=48,
        height=65,
        border_radius=10,
        bgcolor="#1E293B",
        border=ft.border.all(2, "#64748B"),
        content=ft.Text("BOT", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE70),
        alignment=ft.alignment.center,
    )

    enemy_unit = ft.Column(
        [enemy_head, enemy_body],
        spacing=2,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        left=state["enemy_x"],
        top=65,
    )

    # Crosshair (Red Dot)
    crosshair = ft.Container(
        width=34,
        height=34,
        border_radius=17,
        border=ft.border.all(2, ft.Colors.RED_ACCENT_400),
        content=ft.Container(width=6, height=6, border_radius=3, bgcolor=ft.Colors.RED_500),
        alignment=ft.alignment.center,
        left=state["aim_x"],
        top=state["aim_y"],
    )

    arena = ft.Container(
        width=340,
        height=290,
        bgcolor="#111827",
        border_radius=14,
        border=ft.border.all(2, "#1F2937"),
        content=ft.Stack([
            ft.Container(
                content=ft.Text("DRAG FIRE BUTTON UP TO HEADSHOT", size=11, color=ft.Colors.WHITE24),
                left=65,
                top=10,
            ),
            enemy_unit,
            crosshair,
            hit_popup,
        ]),
    )

    def reset_aim():
        state["aim_x"] = 153.0
        state["aim_y"] = 155.0
        crosshair.left = state["aim_x"]
        crosshair.top = state["aim_y"]

    def check_hit():
        ex_center = state["enemy_x"] + 24
        ax_center = state["aim_x"] + 17
        ay_center = state["aim_y"] + 17

        # Head zone: top 65..101, Body zone: 103..168
        if abs(ax_center - ex_center) <= 24 and 60 <= ay_center <= 104:
            state["combo"] += 1
            state["headshots"] += 1
            pts = 100 + (state["combo"] * 10)
            state["score"] += pts
            hit_popup.value = f"RED HEADSHOT! +{pts}"
            hit_popup.color = ft.Colors.RED_400
            hit_popup.opacity = 1
            state["enemy_x"] = float(random.randint(20, 260))
        elif abs(ax_center - ex_center) <= 28 and 105 <= ay_center <= 172:
            state["combo"] = 0
            state["score"] += 30
            hit_popup.value = "BODY SHOT +30"
            hit_popup.color = ft.Colors.AMBER_300
            hit_popup.opacity = 1
        else:
            state["combo"] = 0
            hit_popup.value = "MISS!"
            hit_popup.color = ft.Colors.WHITE54
            hit_popup.opacity = 1

        state["level"] = 1 + (state["headshots"] // 5)
        score_txt.value = f"SCORE: {state['score']}"
        hs_txt.value = f"💀 HS: {state['headshots']} | 🔥 x{state['combo']}"
        level_txt.value = f"LVL {state['level']}"

    def on_drag_update(e: ft.DragUpdateEvent):
        state["aim_x"] = max(5.0, min(300.0, state["aim_x"] + (e.delta_x * state["sensi"])))
        state["aim_y"] = max(5.0, min(250.0, state["aim_y"] + (e.delta_y * state["sensi"])))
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
            width=110,
            height=110,
            border_radius=55,
            bgcolor="#DC2626",
            border=ft.border.all(4, "#FCA5A5"),
            content=ft.Column([
                ft.Icon(ft.Icons.GPS_FIXED, size=34, color=ft.Colors.WHITE),
                ft.Text("FIRE / DRAG", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
            alignment=ft.alignment.center,
        ),
    )

    def change_sensi(e):
        state["sensi"] = e.control.value / 100.0
        sensi_label.value = f"Drag Sensitivity: {int(e.control.value)}"
        page.update()

    sensi_label = ft.Text("Drag Sensitivity: 160", size=13, color=ft.Colors.GREEN_300)
    sensi_slider = ft.Slider(min=100, max=200, value=160, active_color=ft.Colors.ORANGE_500, on_change=change_sensi)

    async def game_loop():
        while state["running"]:
            speed = 3.2 + (state["level"] * 0.9)
            state["enemy_x"] += speed * state["enemy_dir"]
            if state["enemy_x"] >= 270:
                state["enemy_x"] = 270
                state["enemy_dir"] = -1
            elif state["enemy_x"] <= 15:
                state["enemy_x"] = 15
                state["enemy_dir"] = 1

            enemy_unit.left = state["enemy_x"]
            if hit_popup.opacity > 0:
                hit_popup.opacity = max(0, hit_popup.opacity - 0.12)
            page.update()
            await asyncio.sleep(0.04)

    page.add(
        ft.Row([score_txt, level_txt], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        hs_txt,
        arena,
        sensi_label,
        sensi_slider,
        ft.Container(content=fire_pad, alignment=ft.alignment.center, padding=ft.padding.only(top=4)),
        ft.Text("🇧🇩 FF Headshot Arena • By MD HOSSAIN HOWLADER", size=11, color=ft.Colors.WHITE54, text_align=ft.TextAlign.CENTER),
    )

    page.run_task(game_loop)

ft.app(target=main)
