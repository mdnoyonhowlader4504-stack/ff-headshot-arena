import flet as ft
import random
import time
import threading

def main(page: ft.Page):
    page.title = "FF Headshot Arena"
    page.bgcolor = "#090D16"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 8

    state = {
        "score": 0,
        "combo": 0,
        "headshots": 0,
        "level": 1,
        "enemy_x": 150.0,
        "enemy_dir": 1,
        "aim_x": 160.0,
        "aim_y": 115.0,
        "sensi": 160,
        "running": True,
    }

    score_txt = ft.Text("SCORE: 0", size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.AMBER_400)
    hs_txt = ft.Text("HS: 0 | STREAK: x0", size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_400)
    level_txt = ft.Text("LVL 1", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.CYAN_300)
    hit_popup = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_500, left=100, top=10)

    enemy_head = ft.Container(
        width=32,
        height=32,
        border_radius=16,
        bgcolor="#FF2A2A",
        border=ft.border.all(2, ft.Colors.YELLOW_300),
        content=ft.Icon(ft.Icons.PERSON, size=18, color=ft.Colors.WHITE),
        alignment=ft.alignment.center,
    )
    enemy_body = ft.Container(
        width=44,
        height=52,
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
        top=45,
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
        width=340,
        height=190,
        bgcolor="#111827",
        border_radius=12,
        border=ft.border.all(2, "#1F2937"),
        content=ft.Stack([
            enemy_unit,
            crosshair,
            hit_popup,
        ]),
    )

    def update_aim_pos(e):
        state["aim_x"] = float(aim_x_slider.value)
        crosshair.left = state["aim_x"]
        page.update()

    def fire_drag_headshot(e):
        drag_boost = (state["sensi"] - 100) * 0.45
        final_y = max(35.0, 115.0 - 55.0 - (drag_boost * 0.3))
        crosshair.top = final_y

        ex_center = state["enemy_x"] + 22
        ax_center = state["aim_x"] + 14

        if abs(ax_center - ex_center) <= 26 and 40 <= final_y <= 82:
            state["combo"] += 1
            state["headshots"] += 1
            pts = 100 + (state["combo"] * 15)
            state["score"] += pts
            hit_popup.value = f"RED HEADSHOT! +{pts}"
            hit_popup.color = ft.Colors.RED_400
            state["enemy_x"] = float(random.randint(20, 270))
        elif abs(ax_center - ex_center) <= 32:
            state["combo"] = 0
            state["score"] += 30
            hit_popup.value = "BODY +30"
            hit_popup.color = ft.Colors.AMBER_300
        else:
            state["combo"] = 0
            hit_popup.value = "MISS!"
            hit_popup.color = ft.Colors.WHITE54

        state["level"] = 1 + (state["headshots"] // 5)
        score_txt.value = f"SCORE: {state['score']}"
        hs_txt.value = f"HS: {state['headshots']} | STREAK: x{state['combo']}"
        level_txt.value = f"LVL {state['level']}"
        page.update()
        time.sleep(0.12)
        crosshair.top = 115.0
        page.update()

    def change_sensi(e):
        state["sensi"] = int(e.control.value)
        sensi_label.value = f"Drag Sensi: {state['sensi']}"
        page.update()

    aim_x_slider = ft.Slider(min=15, max=295, value=160, width=320, active_color=ft.Colors.CYAN_400, on_change=update_aim_pos)
    sensi_label = ft.Text("Drag Sensi: 160", size=12, color=ft.Colors.GREEN_300)
    sensi_slider = ft.Slider(min=100, max=200, value=160, width=200, active_color=ft.Colors.ORANGE_500, on_change=change_sensi)

    fire_btn = ft.ElevatedButton(
        content=ft.Row([
            ft.Icon(ft.Icons.GPS_FIXED, color=ft.Colors.WHITE),
            ft.Text("DRAG FIRE", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
        ], alignment=ft.MainAxisAlignment.CENTER),
        bgcolor="#DC2626",
        width=180,
        height=48,
        on_click=fire_drag_headshot,
    )

    branding_bar = ft.Text(
        "MADE IN BANGLADESH | Manufactured by MD Hossain Howlader",
        size=11,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.GREEN_ACCENT_400,
    )

    page.add(
        ft.Column([
            ft.Row([score_txt, level_txt], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            hs_txt,
            arena,
            ft.Text("AIM HORIZONTAL (LEFT / RIGHT)", size=10, color=ft.Colors.WHITE54),
            aim_x_slider,
            ft.Row([sensi_label, sensi_slider], alignment=ft.MainAxisAlignment.CENTER),
            fire_btn,
            branding_bar,
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5)
    )

    def game_loop():
        while state["running"]:
            try:
                speed = 3.0 + (state["level"] * 0.8)
                state["enemy_x"] += speed * state["enemy_dir"]
                if state["enemy_x"] >= 280:
                    state["enemy_x"] = 280
                    state["enemy_dir"] = -1
                elif state["enemy_x"] <= 15:
                    state["enemy_x"] = 15
                    state["enemy_dir"] = 1
                enemy_unit.left = state["enemy_x"]
                page.update()
            except Exception:
                pass
            time.sleep(0.06)

    threading.Thread(target=game_loop, daemon=True).start()

ft.app(target=main)
