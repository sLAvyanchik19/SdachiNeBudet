# -*- coding: utf-8 -*-
import sys, traceback

try:
    import json, math, os, platform, random, struct, time, wave, tkinter as tk
    from tkinter import messagebox, ttk

    try:
        import winsound
        HAS_SND = True
    except ImportError:
        HAS_SND = False

    SAVE_FILE = "sdacha_save.json"
    RNG = random.SystemRandom() if hasattr(random, "SystemRandom") else random

    class SoundEngine:
        """Синтезатор мягкого электропиано и 2D-звуков (Без 8-бита, 100% без авторских прав)"""
        def __init__(self):
            self.files = {}
            self.menu_music = None
            self.credits_music = None
            self.tmp_dir = os.path.join(os.environ.get("TEMP", "."), "sdacha_sfx_saratov")
            if HAS_SND:
                try:
                    if not os.path.exists(self.tmp_dir):
                        os.makedirs(self.tmp_dir)
                    self._prebuild()
                except Exception:
                    pass

        def _save_piano_wav(self, fname, notes, rate=22050, vol=0.38):
            path = os.path.join(self.tmp_dir, fname)
            wf = wave.open(path, "wb")
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            frames = bytearray()
            for freq, dur in notes:
                n_samples = int(rate * dur)
                attack = max(1, int(rate * 0.025))
                for i in range(n_samples):
                    if freq <= 0:
                        val = 0
                    else:
                        t = float(i) / rate
                        if i < attack:
                            env = float(i) / attack
                        else:
                            env = math.exp(-2.8 * (float(i - attack) / max(1, n_samples - attack)))
                        s = 0.78 * math.sin(2.0 * math.pi * freq * t) + 0.22 * math.sin(4.0 * math.pi * freq * t)
                        val = int(s * 32767 * vol * env)
                    frames.extend(struct.pack("<h", val))
            wf.writeframes(bytes(frames))
            wf.close()
            return path

        def _prebuild(self):
            self.files["scan"] = self._save_piano_wav("scan.wav", [(1760, 0.06)], vol=0.30)
            self.files["menu"] = self._save_piano_wav("menu.wav", [(659, 0.05)], vol=0.30)
            self.files["pay"] = self._save_piano_wav("pay.wav", [(880, 0.07), (1318, 0.16)], vol=0.36)
            self.files["coin"] = self._save_piano_wav("coin.wav", [(1046, 0.07), (1568, 0.20)], vol=0.38)
            self.files["hack"] = self._save_piano_wav("hack.wav", [(440, 0.06), (554, 0.06), (659, 0.10)], vol=0.34)
            self.files["radar"] = self._save_piano_wav("radar.wav", [(1320, 0.08), (0, 0.05), (1320, 0.08)], vol=0.36)
            self.files["alarm"] = self._save_piano_wav("alarm.wav", [(784, 0.14), (392, 0.18)], vol=0.42)
            self.files["err"] = self._save_piano_wav("err.wav", [(220, 0.18)], vol=0.40)
            self.files["power"] = self._save_piano_wav("power.wav", [(165, 0.26), (110, 0.32)], vol=0.42)
            self.files["ring"] = self._save_piano_wav("ring.wav", [(1318, 0.09), (1174, 0.09), (740, 0.15), (830, 0.15)], vol=0.35)

            for p in (440, 480, 520, 560, 600, 680, 720, 790, 850, 940, 1020, 1100, 1180, 1250, 1450):
                self.files["v_" + str(p)] = self._save_piano_wav("v_{0}.wav".format(p), [(p, 0.035)], vol=0.25)

            # Мягкая фортепианная тема меню "Ночной ларёк" (100% без авторских прав)
            piano_menu_theme = [
                (220, 0.32), (261, 0.32), (329, 0.32), (440, 0.52),
                (392, 0.32), (349, 0.32), (329, 0.55), (0, 0.12),
                (293, 0.32), (349, 0.32), (440, 0.32), (392, 0.52),
                (349, 0.32), (329, 0.32), (293, 0.55), (0, 0.12),
                (246, 0.32), (329, 0.32), (392, 0.32), (493, 0.52),
                (440, 0.32), (392, 0.32), (329, 0.55), (0, 0.12),
                (261, 0.32), (293, 0.32), (329, 0.32), (246, 0.32),
                (220, 0.75), (0, 0.30),
            ]
            self.menu_music = self._save_piano_wav("piano_night_kiosk.wav", piano_menu_theme, vol=0.28)

            # Мягкая лирическая фортепианная тема титров "Саратовский рассвет" (без АП)
            piano_credits_theme = [
                (329, 0.36), (392, 0.36), (493, 0.36), (659, 0.60),
                (587, 0.34), (523, 0.34), (493, 0.64), (0, 0.14),
                (440, 0.36), (523, 0.36), (659, 0.36), (587, 0.58),
                (493, 0.34), (440, 0.34), (392, 0.64), (0, 0.14),
                (349, 0.36), (440, 0.36), (523, 0.36), (587, 0.54),
                (523, 0.34), (493, 0.34), (440, 0.54), (0, 0.12),
                (392, 0.34), (493, 0.34), (392, 0.34), (329, 0.80), (0, 0.30),
            ]
            self.credits_music = self._save_piano_wav("piano_volga_sunset.wav", piano_credits_theme, vol=0.30)
        def play(self, name, enabled=True):
            if not HAS_SND or not enabled: return
            path = self.files.get(name)
            if path and os.path.exists(path):
                try:
                    winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
                except Exception:
                    pass

        def play_music(self, enabled=True, track="menu"):
            if not HAS_SND or not enabled: return
            path = self.credits_music if track == "credits" else self.menu_music
            if path:
                try:
                    winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
                except Exception:
                    pass

        def stop_music(self):
            if not HAS_SND: return
            try:
                winsound.PlaySound(None, 0)
            except Exception:
                pass

    class SdachiNeBudetGame:
        def __init__(self, root):
            self.root = root
            self.root.title("СДАЧИ НЕ БУДЕТ: 5 Ночей у Петровича [Smooth 2D Saratov Edition]")
            self.root.geometry("980x670")
            self.root.configure(bg="#0b111a")
            self.is_fullscreen = False
            self.hardcore_mode = False
            self.moon_egg_used = False

            self.cn_revizor = 10
            self.cn_patience = 10
            self.cn_power = 10
            self.is_custom_night = False

            self._set_app_icon()
            self.snd = SoundEngine()

            s = ttk.Style()
            for t in ('vista', 'xpnative', 'winnative', 'clam'):
                if t in s.theme_names():
                    s.theme_use(t); break
            s.configure("RMK.Treeview", font=("Tahoma", 9), rowheight=20)
            s.configure("RMK.Treeview.Heading", font=("Tahoma", 9, "bold"))

            self.os_ver = "{0} {1}".format(platform.system(), platform.release())
            self.snd_on = tk.BooleanVar(value=True)
            self.game_running = False
            self.timer_id = None
            self.talk_id = None
            self.anim_id = None
            self.marquee_id = None
            self.recent_clients = []

            self.night_num = 1
            self.cash_vault = 5000.00
            self.pocket_cash = 0.00
            self.max_patience = 100
            self.tips_bonus = 0.0
            self.bribe_level = 0
            self.load_progress()

            self.cat = [
                ("001", "Пакет-майка 'Успех'", 8.00, False),
                ("002", "Батон Нарезной", 35.00, False),
                ("003", "Молоко 2.5%", 70.00, False),
                ("004", "Лапша 'Быстрорак'", 55.00, False),
                ("005", "Сосиски 'Народная цена'", 100.00, False),
                ("006", "Семечки 'От Петровича'", 50.00, False),
                ("007", "Энергетик 'ИСКРА ВВЕРХ'", 75.00, True),
                ("008", "Пиво 'Арктика 9'", 65.00, True),
                ("009", "Пиво 'Рыбалка Крепкое'", 140.00, True),
                ("010", "Пельмени 'Вилкарев'", 190.00, False),
                ("011", "Сухарики 'Кирики'", 25.00, False),
                ("012", "Кола 'Добрый Вечер'", 85.00, False),
                ("013", "Шаурма от Вазгена (Сырная)", 180.00, False),
                ("014", "Сырок 'Б.Ю. Агрокомп'", 45.00, False),
            ]

            self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
            self.main_box = tk.Frame(self.root, bg="#0b111a")
            self.main_box.pack(fill=tk.BOTH, expand=True)

            if self.is_fullscreen:
                self._apply_fullscreen_state()

            self.show_main_menu()
        def _apply_fullscreen_state(self):
            try:
                self.root.attributes("-fullscreen", self.is_fullscreen)
            except Exception:
                if self.is_fullscreen:
                    w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
                    self.root.geometry("{0}x{1}+0+0".format(w, h))
                else:
                    self.root.geometry("980x670+100+60")
            self.root.update_idletasks()

        def toggle_fullscreen(self):
            self.is_fullscreen = not self.is_fullscreen
            self.save_progress()
            self._apply_fullscreen_state()
            if not self.game_running:
                self.show_main_menu()

        def _set_app_icon(self):
            try:
                ico = tk.PhotoImage(width=32, height=32)
                ico.put("#0b111a", to=(0, 0, 32, 32))
                ico.put("#50fa7b", to=(0, 0, 32, 2))
                ico.put("#50fa7b", to=(0, 30, 32, 32))
                ico.put("#50fa7b", to=(0, 0, 2, 32))
                ico.put("#50fa7b", to=(30, 0, 32, 32))
                ico.put("#2e4053", to=(4, 5, 28, 10))
                ico.put("#50fa7b", to=(7, 6, 25, 9))
                ico.put("#1c2833", to=(5, 10, 27, 28))
                ico.put("#070b09", to=(9, 13, 23, 22))
                ico.put("#f1c40f", to=(11, 16, 12, 18))
                ico.put("#f1c40f", to=(15, 16, 16, 18))
                self.root.iconphoto(True, ico)
                self._app_ico_ref = ico
            except Exception:
                pass

        def save_progress(self):
            data = {
                "night_num": self.night_num,
                "cash_vault": self.cash_vault,
                "pocket_cash": self.pocket_cash,
                "max_patience": self.max_patience,
                "tips_bonus": self.tips_bonus,
                "bribe_level": self.bribe_level,
                "is_fullscreen": self.is_fullscreen,
                "hardcore_mode": self.hardcore_mode
            }
            try:
                with open(SAVE_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f)
            except Exception:
                pass

        def load_progress(self):
            if os.path.exists(SAVE_FILE):
                try:
                    with open(SAVE_FILE, "r", encoding="utf-8") as f:
                        d = json.load(f)
                    self.night_num = d.get("night_num", 1)
                    self.cash_vault = d.get("cash_vault", 5000.00)
                    self.pocket_cash = d.get("pocket_cash", 0.00)
                    self.max_patience = d.get("max_patience", 100)
                    self.tips_bonus = d.get("tips_bonus", 0.0)
                    self.bribe_level = d.get("bribe_level", 0)
                    self.is_fullscreen = d.get("is_fullscreen", False)
                    self.hardcore_mode = d.get("hardcore_mode", False)
                except Exception:
                    pass

        def beep(self, k="scan", pitch=1000):
            if k == "voice":
                self.snd.play("v_" + str(pitch), self.snd_on.get())
            else:
                self.snd.play(k, self.snd_on.get())

        def on_sound_toggle(self):
            if not self.snd_on.get():
                self.snd.stop_music()
            elif not self.game_running:
                self.snd.play_music(True, "menu")

        def clear_box(self):
            for tid in (self.timer_id, self.talk_id, self.anim_id, self.marquee_id):
                if tid:
                    try:
                        self.root.after_cancel(tid)
                    except Exception:
                        pass
            self.timer_id = self.talk_id = self.anim_id = self.marquee_id = None
            for w in self.main_box.winfo_children():
                w.destroy()

        def type_speech(self, text, pitch=940, idx=0):
            if not self.game_running: return
            if idx <= len(text):
                self.l_corder.config(text=text[:idx])
                if idx < len(text) and text[idx] not in (" ", ",", ".", "!", "?", "«", "»") and idx % 3 == 0:
                    self.beep("voice", pitch)
                self.talk_id = self.root.after(30, self.type_speech, text, pitch, idx + 1)

        def show_main_menu(self):
            self.game_running = False
            self.clear_box()
            self.snd.play_music(self.snd_on.get(), "menu")

            wrap = tk.Frame(self.main_box, bg="#0b111a")
            wrap.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

            left_m = tk.Frame(wrap, bg="#141e2b", width=360, bd=0, highlightbackground="#283747", highlightthickness=2)
            left_m.pack(side=tk.LEFT, fill=tk.Y, padx=(4, 8), pady=4)
            left_m.pack_propagate(False)

            tk.Label(left_m, text="sLAvyanchik19 PRESENTS", fg="#50fa7b", bg="#141e2b", font=("Tahoma", 11, "bold")).pack(pady=(18, 2))
            tk.Label(left_m, text="Саратов • Сенной рынок • Smooth 2D", fg="#f1c40f", bg="#141e2b", font=("Tahoma", 9, "bold")).pack(pady=(0, 14))

            has_save = os.path.exists(SAVE_FILE) and self.night_num > 1
            if has_save:
                tk.Button(
                    left_m, text=">> ПРОДОЛЖИТЬ (НОЧЬ {0} из 5)".format(self.night_num),
                    bg="#d68910", fg="white", font=("Tahoma", 10, "bold"),
                    bd=0, relief=tk.FLAT, anchor=tk.W, padx=16, height=2, cursor="hand2",
                    command=lambda: self.start_night(continue_save=True)
                ).pack(fill=tk.X, padx=18, pady=4)

            fs_txt = "[#] ЭКРАН: ПОЛНЫЙ [F11]" if self.is_fullscreen else "[#] ЭКРАН: ОКОННЫЙ [F11]"
            menu_btns = [
                (">> НОВАЯ ИГРА (НОЧЬ 1)", "#1e8449", lambda: self.start_night(continue_save=False)),
                ("[*] 6-Я НОЧЬ: CUSTOM NIGHT", "#6c3483", self.open_custom_night),
                (fs_txt, "#1f618d", self.toggle_fullscreen),
                ("[?] ИНСТРУКТАЖ КАССИРА", "#212f3d", self.show_rules),
                ("[i] ОБ АВТОРЕ (sLAvyanchik19)", "#212f3d", self.show_about),
                ("[~] ТИТРЫ СОЗДАТЕЛЯ", "#212f3d", self.show_credits),
                ("[X] ВЫХОД ИЗ ИГРЫ", "#641e16", self.on_exit),
            ]

            for txt, col, cmd in menu_btns:
                tk.Button(
                    left_m, text=txt, bg=col, fg="white",
                    activebackground="#50fa7b", activeforeground="black",
                    font=("Tahoma", 9, "bold"), bd=0, relief=tk.FLAT,
                    anchor=tk.W, padx=16, height=2, cursor="hand2", command=cmd
                ).pack(fill=tk.X, padx=18, pady=3)

            if self.hardcore_mode:
                tk.Label(left_m, text="[!] АКТИВЕН КРОВАВЫЙ ХАРДКОР (x2 НАВАР)", fg="#ff5555", bg="#141e2b", font=("Tahoma", 8, "bold")).pack(pady=(6, 0))

            tk.Checkbutton(
                left_m, text="Музыка электропиано и звук (No Copyright)", variable=self.snd_on,
                bg="#141e2b", fg="#aab7b8", selectcolor="#141e2b", font=("Tahoma", 8),
                command=self.on_sound_toggle
            ).pack(side=tk.BOTTOM, pady=(0, 6))

            tk.Label(
                left_m, text="ОС: {0} | Карман: {1:.0f} р.".format(self.os_ver, self.pocket_cash),
                bg="#141e2b", fg="#7f8c8d", font=("Tahoma", 8)
            ).pack(side=tk.BOTTOM, pady=2)
            cv = tk.Canvas(wrap, bg="#0b111a", highlightthickness=0)
            cv.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(4, 4), pady=4)
            self.root.update_idletasks()

            cw = max(580, cv.winfo_width())
            ch = max(600, cv.winfo_height())
            # Если включен полный экран и справа стоит шаурмечная Вазгена, центрируем ларёк по левой половине
            kiosk_cx = (cw // 3) if self.is_fullscreen else (cw // 2)
            ground_y = ch - 145

            # Плавное ночное небо на всю ширину
            cv.create_rectangle(0, 0, cw + 50, ground_y // 3, fill="#090e16", outline="")
            cv.create_rectangle(0, ground_y // 3, cw + 50, (ground_y * 2) // 3, fill="#0e1622", outline="")
            cv.create_rectangle(0, (ground_y * 2) // 3, cw + 50, ground_y, fill="#131e2e", outline="")

            random.seed(42)
            for _ in range(55):
                sx, sy = random.randint(20, max(560, cw - 20)), random.randint(15, max(120, ground_y - 180))
                r = random.choice([1.5, 2.0, 2.5])
                cv.create_oval(sx - r, sy - r, sx + r, sy + r, fill="#f9e79f", outline="")

            # Луна справа вверху
            mx = cw - 95
            cv.create_oval(mx - 38, 17, mx + 48, 103, fill="#162233", outline="")
            cv.create_oval(mx - 28, 27, mx + 38, 93, fill="#1f3047", outline="")
            moon = cv.create_oval(mx - 20, 35, mx + 30, 85, fill="#fcf3cf", outline="#0b111a", width=2)
            cv.create_oval(mx - 8, 30, mx + 40, 78, fill="#0e1622", outline="")
            def click_moon(e):
                if not self.moon_egg_used:
                    self.moon_egg_used = True
                    self.pocket_cash += 500.0
                    self.save_progress()
                    messagebox.showinfo("ПАСХАЛКА САРАТОВА!", "Ты нашел тайник у Сенного рынка под светом луны!\n+500 руб. закинуто тебе в карман!")
                    self.show_main_menu()
            cv.tag_bind(moon, "<Button-1>", click_moon)

            # Асфальт и уличный фонарь слева
            cv.create_rectangle(0, ground_y, cw + 50, ch + 50, fill="#1a2430", outline="#080b0f", width=3)
            fx = max(45, kiosk_cx - 250)
            cv.create_polygon(fx - 15, ground_y - 310, fx + 15, ground_y - 310, fx + 115, ground_y, fx - 85, ground_y, fill="#1d2b3a", outline="")
            cv.create_polygon(fx - 10, ground_y - 310, fx + 10, ground_y - 310, fx + 75, ground_y, fx - 55, ground_y, fill="#243547", outline="")
            cv.create_rectangle(fx - 5, ground_y - 310, fx + 5, ground_y, fill="#34495e", outline="#080b0f", width=2)
            cv.create_polygon(fx - 26, ground_y - 310, fx + 26, ground_y - 310, fx + 14, ground_y - 324, fx - 14, ground_y - 324, fill="#5d6d7e", outline="#080b0f", width=2)
            cv.create_oval(fx - 10, ground_y - 313, fx + 10, ground_y - 304, fill="#fcf3cf", outline="")

            # Ларёк Петровича строго по центру kiosk_cx
            lx1, lx2 = kiosk_cx - 180, kiosk_cx + 180
            ly1, ly2 = ground_y - 250, ground_y
            cv.create_rectangle(lx1, ly1, lx2, ly2, fill="#22313f", outline="#080b0f", width=4)
            cv.create_polygon(lx1 - 18, ly1, lx2 + 18, ly1, lx2 - 4, ly1 - 32, lx1 + 4, ly1 - 32, fill="#34495e", outline="#080b0f", width=3)

            neon_col = "#ff5555" if self.hardcore_mode else "#50fa7b"
            sign_box = cv.create_polygon(
                kiosk_cx - 165, ly1 - 90, kiosk_cx + 165, ly1 - 90, kiosk_cx + 165, ly1 - 38, kiosk_cx - 165, ly1 - 38,
                fill="#101822", outline=neon_col, width=3, smooth=True
            )
            sign_txt = cv.create_text(kiosk_cx, ly1 - 64, text="СДАЧИ НЕ БУДЕТ", fill=neon_col, font=("Tahoma", 20, "bold"))
            def click_sign(e):
                self.hardcore_mode = not self.hardcore_mode
                self.save_progress()
                state = "ВКЛЮЧЕН! (Выручка и чаевые x2, но ревизоры злее!)" if self.hardcore_mode else "ВЫКЛЮЧЕН (Обычный режим)."
                messagebox.showinfo("КРОВАВЫЙ ХАРДКОР-РЕЖИМ", "Режим 'Кровавая смена' {0}".format(state))
                self.show_main_menu()
            cv.tag_bind(sign_box, "<Button-1>", click_sign)
            cv.tag_bind(sign_txt, "<Button-1>", click_sign)

            cv.create_text(kiosk_cx, ly1 - 16, text='5 НОЧЕЙ У ПЕТРОВИЧА • СЕННОЙ РЫНОК', fill="#f1c40f", font=("Tahoma", 9, "bold"))

            # Окошко и силуэт кассира
            wx1, wx2 = kiosk_cx - 110, kiosk_cx + 110
            wy1, wy2 = ly1 + 40, ly1 + 170
            cv.create_rectangle(wx1, wy1, wx2, wy2, fill="#0b1219", outline="#080b0f", width=3)
            cv.create_oval(kiosk_cx - 18, wy1 + 34, kiosk_cx + 18, wy1 + 70, fill="#1c2833", outline="#080b0f", width=2)
            cv.create_oval(kiosk_cx - 24, wy1 + 68, kiosk_cx + 24, wy2 + 2, fill="#1c2833", outline="#080b0f", width=2)
            cv.create_oval(kiosk_cx - 9, wy1 + 48, kiosk_cx - 3, wy1 + 53, fill=neon_col, outline="")
            cv.create_oval(kiosk_cx + 3, wy1 + 48, kiosk_cx + 9, wy1 + 53, fill=neon_col, outline="")

            for gx in range(wx1 + 20, wx2 - 10, 25):
                cv.create_line(gx, wy1, gx, wy2, fill="#566573", width=2)
            cv.create_line(wx1, (wy1 + wy2) // 2, wx2, (wy1 + wy2) // 2, fill="#566573", width=2)
            cv.create_rectangle(wx1 - 15, wy2, wx2 + 15, wy2 + 16, fill="#7f8c8d", outline="#080b0f", width=3)

            # Шаурмечная Дяди Вазгена (в полноэкранном режиме справа)
            if self.is_fullscreen:
                vx = kiosk_cx + 270
                cv.create_rectangle(vx, ground_y - 240, vx + 310, ground_y, fill="#3b261d", outline="#080b0f", width=4)
                cv.create_polygon(vx - 15, ground_y - 240, vx + 325, ground_y - 240, vx + 305, ground_y - 275, vx + 5, ground_y - 275, fill="#a93226", outline="#080b0f", width=3)
                cv.create_polygon(vx + 20, ground_y - 325, vx + 290, ground_y - 325, vx + 290, ground_y - 282, vx + 20, ground_y - 282, fill="#1b0d06", outline="#f39c12", width=3, smooth=True)
                cv.create_text(vx + 155, ground_y - 304, text="ШАУРМА У ВАЗГЕНА", fill="#f39c12", font=("Tahoma", 14, "bold"))
                cv.create_rectangle(vx + 25, ground_y - 190, vx + 115, ground_y, fill="#1c110b", outline="#080b0f", width=3)
                cv.create_rectangle(vx + 145, ground_y - 200, vx + 285, ground_y - 90, fill="#26190f", outline="#f39c12", width=3)
                cv.create_text(vx + 215, ground_y - 155, text="ТАНДЫР\n24 ЧАСА", fill="#e67e22", font=("Tahoma", 9, "bold"))

                gx, gy = vx + 70, ground_y - 115
                cv.create_oval(gx - 22, gy + 108, gx + 22, gy + 120, fill="#111822", outline="")
                cv.create_rectangle(gx - 13, gy + 75, gx - 3, gy + 115, fill="#1c2833", outline="#080b0f", width=2)
                cv.create_rectangle(gx + 3, gy + 75, gx + 13, gy + 115, fill="#1c2833", outline="#080b0f", width=2)
                cv.create_oval(gx - 20, gy + 16, gx + 20, gy + 78, fill="#c0392b", outline="#080b0f", width=3)
                cv.create_line(gx - 18, gy + 24, gx - 26, gy + 45, gx - 22, gy + 65, fill="#c0392b", width=7, capstyle=tk.ROUND, smooth=True)
                cv.create_rectangle(gx - 14, gy + 32, gx + 14, gy + 82, fill="#fdfefe", outline="#080b0f", width=2)
                cv.create_oval(gx - 15, gy - 14, gx + 15, gy + 18, fill="#a0612d", outline="#080b0f", width=3)
                cv.create_polygon(gx - 18, gy - 10, gx - 12, gy - 26, gx, gy - 30, gx + 12, gy - 26, gx + 18, gy - 10, fill="#ffffff", outline="#080b0f", width=2, smooth=True)
                cv.create_arc(gx - 10, gy - 4, gx - 2, gy + 4, start=0, extent=180, style=tk.ARC, outline="#080b0f", width=2)
                cv.create_arc(gx + 2, gy - 4, gx + 10, gy + 4, start=0, extent=180, style=tk.ARC, outline="#080b0f", width=2)
                cv.create_arc(gx - 8, gy + 3, gx + 8, gy + 13, start=180, extent=180, fill="white", outline="#080b0f", width=2)

                arm_tag = "vazgen_arm"
                def anim_vazgen(t=0.0):
                    if self.game_running or not cv.winfo_exists(): return
                    cv.delete(arm_tag)
                    dy = math.sin(t) * 9.0
                    cv.create_line(gx + 18, gy + 24, gx + 34, gy + 14 + dy * 0.5, gx + 46, gy + 4 + dy, fill="#c0392b", width=7, capstyle=tk.ROUND, smooth=True, tags=arm_tag)
                    cv.create_oval(gx + 41, gy - 1 + dy, gx + 51, gy + 9 + dy, fill="#a0612d", outline="#080b0f", width=2, tags=arm_tag)
                    self.anim_id = self.root.after(16, anim_vazgen, t + 0.12)
                anim_vazgen(0.0)

                vaz_hit = cv.create_rectangle(gx - 30, gy - 32, gx + 54, gy + 115, fill="", outline="")
                def click_vazgen(e):
                    messagebox.showinfo("Салам от Дяди Вазгена!", "«Эй, дорогой! Держи горячую шаурму с сыром у Сенного рынка за счет заведения!»")
                cv.tag_bind(vaz_hit, "<Button-1>", click_vazgen)

            # Нижний текст строго по центру всего правого холста (cw // 2), без наездов!
            text_cx = cw // 2
            marquee_txt = cv.create_text(
                text_cx, ground_y + 34,
                text="НОЧЬ. ТЫ. КАССА. И 5 СМЕН У СЕННОГО РЫНКА.  •  [F11] - ПОЛНЫЙ ЭКРАН  •  КЛИК ПО ВЫВЕСКЕ - ХАРДКОР",
                fill="#82e0aa", font=("Tahoma", 9, "bold"), justify=tk.CENTER, width=cw - 30
            )
            cv.create_text(
                text_cx, ground_y + 72,
                text="Вячеслав Хорошун (sLAvyanchik19), 15 лет — Саратовская область\nРазраб Славянчик ждет вас в гости еще раз и копит на новый комп!",
                fill="#50fa7b", font=("Tahoma", 9, "bold"), justify=tk.CENTER, width=cw - 30
            )

            def anim_marquee(phase=0):
                if self.game_running or not cv.winfo_exists(): return
                cols = ["#50fa7b", "#f1c40f", "#8be9fd", "#ff5555" if self.hardcore_mode else "#82e0aa"]
                cv.itemconfig(marquee_txt, fill=cols[phase % len(cols)])
                self.marquee_id = self.root.after(550, anim_marquee, phase + 1)
            anim_marquee(0)


        def open_custom_night(self):
            self.beep("hack")
            w = tk.Toplevel(self.root)
            w.title("6-Я НОЧЬ: CUSTOM NIGHT (СВОЯ ИГРА)")
            w.geometry("420x340")
            w.configure(bg="#141e2b")
            w.resizable(False, False)

            tk.Label(w, text="НАСТРОЙКА КОШМАРА (0 - 20)", fg="#f1c40f", bg="#141e2b", font=("Tahoma", 13, "bold")).pack(pady=(14, 6))
            tk.Label(w, text="Выставь 20/20/20 для Секретной Концовки №4!", fg="#ff5555", bg="#141e2b", font=("Tahoma", 9, "bold")).pack(pady=(0, 12))

            s_rev = tk.Scale(w, from_=0, to=20, orient=tk.HORIZONTAL, label="Агрессия конвоя ревизоров:", bg="#141e2b", fg="white", highlightthickness=0, length=340)
            s_rev.set(self.cn_revizor); s_rev.pack(pady=4)

            s_pat = tk.Scale(w, from_=0, to=20, orient=tk.HORIZONTAL, label="Нервозность покупателей:", bg="#141e2b", fg="white", highlightthickness=0, length=340)
            s_pat.set(self.cn_patience); s_pat.pack(pady=4)

            s_pow = tk.Scale(w, from_=0, to=20, orient=tk.HORIZONTAL, label="Сбои проводки и звонки Петровича:", bg="#141e2b", fg="white", highlightthickness=0, length=340)
            s_pow.set(self.cn_power); s_pow.pack(pady=4)

            def launch_cn():
                self.cn_revizor = s_rev.get()
                self.cn_patience = s_pat.get()
                self.cn_power = s_pow.get()
                w.destroy()
                self.start_night(continue_save=True, custom=True)

            tk.Button(w, text=">> ЗАПУСТИТЬ КАСТОМНУЮ НОЧЬ <<", bg="#6c3483", fg="white", font=("Tahoma", 10, "bold"), bd=0, pady=8, cursor="hand2", command=launch_cn).pack(fill=tk.X, padx=30, pady=16)

        def on_exit(self):
            self.snd.stop_music()
            self.root.destroy()

        def show_rules(self):
            messagebox.showinfo(
                "Инструктаж кассира (5 Ночей + Custom Night)",
                "1. Отработай 5 ночей у Сенного рынка (с 23:00 до 08:00). Смена длится ~3.5 минуты.\n"
                "2. ПОДСКАЗКА НА СТОЛИКЕ: когда терпение клиента падает ниже 55%, на столе загорается табличка — за наличку он берет или по бартеру!\n"
                "3. ИНТЕРАКТИВ: [R] Рубильник (если выбьет свет), [T] Мобила Петровича, [C] Чифир от сна.\n"
                "4. [ПРОБЕЛ] ШУХЕР: прячет читы при подходе ревизоров!"
            )

        def show_about(self):
            messagebox.showinfo(
                "Об авторе — sLAvyanchik19",
                "Игра: СДАЧИ НЕ БУДЕТ — 5 Ночей у Петровича\n"
                "Разработчик: Хорошун Вячеслав (sLAvyanchik19), 15 лет.\n"
                "Родной край: Саратовская область.\n\n"
                "Я молодой программист, который в одиночку с нуля сколотил эту игру!\n"
                "За время разработки наступила зима, поддерживал чёрный кот Кеша,\n"
                "было выпито 15 кружек чая и 6 кофе ночью.\n"
                "Разраб Славянчик ждет вас в гости еще раз и копит на новый комп!"
            )
        def show_credits(self):
            self.clear_box()
            self.snd.play_music(self.snd_on.get(), "credits")
            cv = tk.Canvas(self.main_box, bg="#0b111a", highlightthickness=0)
            cv.pack(fill=tk.BOTH, expand=True)
            self.root.update_idletasks()

            w = max(960, cv.winfo_width())
            h = max(650, cv.winfo_height())
            cx = w // 2

            snowflakes = []
            for _ in range(45):
                sx = RNG.randint(10, w - 10)
                sy = RNG.randint(10, h - 10)
                sr = RNG.choice([2, 3])
                sf = cv.create_oval(sx, sy, sx + sr, sy + sr, fill="#d6eaf8", outline="")
                snowflakes.append(sf)

            credits_data = [
                ("СДАЧИ НЕ БУДЕТ", "#50fa7b", 26),
                ("5 НОЧЕЙ В ЛАРЬКЕ У ПЕТРОВИЧА • СЕННОЙ РЫНОК", "#f1c40f", 13),
                ("", "white", 10),
                ("МУЗЫКА И ЗВУК (100% ORIGINAL NO COPYRIGHT):", "#8be9fd", 11),
                ("Электропиано: 'Ночной ларёк' и 'Саратовский рассвет'", "#ff79c6", 12),
                ("", "white", 10),
                ("АВТОР ИДЕИ, СЮЖЕТА И ГЕЙМДИЗАЙНА:", "#82e0aa", 12),
                ("Хорошун Вячеслав (sLAvyanchik19)", "white", 17),
                ("Молодой программист (15 лет) из Саратовской области", "#f9e79f", 12),
                ("Сколотил эту игру полностью в одиночку!", "#50fa7b", 12),
                ("", "white", 10),
                ("ХРОНИКА РОЖДЕНИЯ ПРОЕКТА:", "#82e0aa", 12),
                ("Пока писался код, за окном успела наступить зима...", "#8be9fd", 12),
                ("На протяжении всей разработки поддерживала чёрная котость!", "#f1c40f", 12),
                ("Выпито за кодом: 15 кружек чая и 6 кружек кофе глубокой ночью", "#58d68d", 11),
                ("Прослушано: 7 песен Михаила Круга и 2 песни Трофимова", "#f1c40f", 11),
                ("", "white", 10),
                ("ОТДЕЛЬНЫЕ ОТСЫЛКИ И ПАСХАЛКИ:", "#82e0aa", 12),
                ("Вдохновлено: Five Nights at Freddy's, Bad Parenting, Papers Please", "white", 10),
                ("Передаем салют легендам YouTube:", "#f1c40f", 11),
                ("Windy31 • Kuplinov > Play • Marmok • TheBrainDit", "#50fa7b", 13),
                ("Спасибо за атмосферу, бессонные ночи и крутые летсплеи!", "#aab7b8", 10),
                ("", "white", 10),
                ("ОСОБАЯ БЛАГОДАРНОСТЬ:", "#82e0aa", 12),
                ("Маме, деду и чёрному вислоухому коту Кеше за поддержку!", "#58d68d", 13),
                ("Петровичу за вишнёвую ВАЗ-2109, Дяде Вазгену за шаурму", "white", 11),
                ("", "white", 12),
                ("==========================================================", "#566573", 10),
                ("РАЗРАБ СЛАВЯНЧИК (sLAvyanchik19) ЖДЕТ ВАС В ГОСТИ ЕЩЕ РАЗ", "#f1c40f", 14),
                ("И КОПИТ НА НОВЫЙ КОМП! СПАСИБО ЗА ИГРУ!", "#50fa7b", 14),
                ("==========================================================", "#566573", 10),
                ("© 2026 sLAvyanchik19 • Саратовская область", "#566573", 10),
            ]

            items = []
            y = h + 40
            for txt, col, sz in credits_data:
                if txt:
                    tid = cv.create_text(cx, y, text=txt, fill=col, font=("Tahoma", sz, "bold"), justify=tk.CENTER)
                    items.append(tid)
                y += 35

            # Детализированный 2D-мультяшный белый седан в саратовских степях (слева внизу)
            sx, sy = 40, h - 115
            cv.create_oval(sx - 5, sy + 44, sx + 195, sy + 64, fill="#1e8449", outline="#0b2e19", width=2)
            cv.create_oval(sx + 8, sy + 40, sx + 182, sy + 54, fill="#114b29", outline="")
            cv.create_polygon(
                sx + 12, sy + 42, sx + 18, sy + 20, sx + 54, sy + 2,
                sx + 132, sy + 2, sx + 168, sy + 20, sx + 178, sy + 42,
                fill="#f8f9f9", outline="#080b0f", width=3, smooth=True
            )
            cv.create_line(sx + 58, sy + 6, sx + 128, sy + 6, fill="#ffffff", width=3)
            cv.create_polygon(sx + 58, sy + 7, sx + 94, sy + 7, sx + 94, sy + 20, sx + 28, sy + 20, fill="#1b2631", outline="#080b0f", width=2)
            cv.create_polygon(sx + 98, sy + 7, sx + 130, sy + 7, sx + 158, sy + 20, sx + 98, sy + 20, fill="#1b2631", outline="#080b0f", width=2)
            cv.create_oval(sx + 168, sy + 25, sx + 178, sy + 33, fill="#fcf3cf", outline="#080b0f", width=2)
            cv.create_rectangle(sx + 12, sy + 35, sx + 178, sy + 41, fill="#d5dbdb", outline="#080b0f", width=1)
            for wx in (sx + 28, sx + 132):
                cv.create_oval(wx, sy + 28, wx + 30, sy + 58, fill="#17202a", outline="#000000", width=3)
                cv.create_oval(wx + 7, sy + 35, wx + 23, sy + 51, fill="#bdc3c7", outline="#2c3e50", width=2)
            cv.create_text(sx + 95, sy + 74, text="Белый седан • Саратов [64]", fill="#82e0aa", font=("Tahoma", 8, "bold"))

                       # 2D-иллюстрация чёрного вислоухого кота Кеши на светлом коврике (справа внизу)
            kx, ky = w - 125, h - 115
            cv.create_oval(kx - 52, ky + 38, kx + 58, ky + 76, fill="#1f2d3d", outline="#5d6d7e", width=2)
            cv.create_line(kx + 22, ky + 45, kx + 50, ky + 30, kx + 56, ky + 8, fill="#17202a", width=10, capstyle=tk.ROUND, smooth=True)
            cv.create_line(kx + 22, ky + 45, kx + 50, ky + 30, kx + 56, ky + 8, fill="#566573", width=2, capstyle=tk.ROUND, smooth=True)
            cv.create_oval(kx - 28, ky + 5, kx + 28, ky + 62, fill="#17202a", outline="#7f8c8d", width=2)
            cv.create_oval(kx - 20, ky + 52, kx - 4, ky + 66, fill="#1c2833", outline="#7f8c8d", width=2)
            cv.create_oval(kx + 4, ky + 52, kx + 20, ky + 66, fill="#1c2833", outline="#7f8c8d", width=2)
            cv.create_oval(kx - 26, ky - 34, kx + 26, ky + 14, fill="#17202a", outline="#7f8c8d", width=2)
            cv.create_polygon(kx - 25, ky - 20, kx - 31, ky - 33, kx - 12, ky - 32, fill="#17202a", outline="#7f8c8d", width=2, smooth=True)
            cv.create_polygon(kx + 25, ky - 20, kx + 31, ky - 33, kx + 12, ky - 32, fill="#17202a", outline="#7f8c8d", width=2, smooth=True)
            cv.create_oval(kx - 16, ky - 18, kx - 4, ky - 6, fill="#f4d03f", outline="#000000", width=1)
            cv.create_oval(kx + 4, ky - 18, kx + 16, ky - 6, fill="#f4d03f", outline="#000000", width=1)
            cv.create_oval(kx - 11, ky - 16, kx - 9, ky - 8, fill="#000000", outline="")
            cv.create_oval(kx + 9, ky - 16, kx + 11, ky - 8, fill="#000000", outline="")
            cv.create_oval(kx - 13, ky - 16, kx - 11, ky - 14, fill="white", outline="")
            cv.create_oval(kx + 7, ky - 16, kx + 9, ky - 14, fill="white", outline="")
            cv.create_polygon(kx - 3, ky - 4, kx + 3, ky - 4, kx, ky, fill="#85929e", outline="")
            cv.create_line(kx - 14, ky - 2, kx - 38, ky - 6, fill="#bdc3c7", width=1)
            cv.create_line(kx - 14, ky + 1, kx - 38, ky + 3, fill="#bdc3c7", width=1)
            cv.create_line(kx + 14, ky - 2, kx + 38, ky - 6, fill="#bdc3c7", width=1)
            cv.create_line(kx + 14, ky + 1, kx + 38, ky + 3, fill="#bdc3c7", width=1)
            cv.create_text(kx, ky + 84, text="Кеша • Чёрная котость", fill="#f4d03f", font=("Tahoma", 8, "bold"))
 
            def scroll_credits():
                if not self.main_box.winfo_exists(): return
                all_above = True
                for tid in items:
                    if cv.winfo_exists():
                        cv.move(tid, 0, -0.65)
                        coords = cv.coords(tid)
                        if coords and coords[1] > -30:
                            all_above = False
                for sf in snowflakes:
                    if cv.winfo_exists():
                        cv.move(sf, 0, 1.2)
                        sc = cv.coords(sf)
                        if sc and sc[1] > h:
                            cv.coords(sf, RNG.randint(10, w - 10), -5, RNG.randint(10, w - 10) + 3, -2)
                if not all_above and cv.winfo_exists():
                    self.timer_id = self.root.after(16, scroll_credits)
                elif cv.winfo_exists():
                    self.show_main_menu()

            tk.Button(
                cv, text="<< В ГЛАВНОЕ МЕНЮ", bg="#1e8449", fg="white",
                font=("Tahoma", 10, "bold"), bd=0, padx=14, pady=6, cursor="hand2", command=self.show_main_menu
            ).place(x=20, y=20)

            scroll_credits()

        def show_ending_scene(self):
            self.clear_box()
            self.snd.play_music(self.snd_on.get(), "credits")
            cv = tk.Canvas(self.main_box, bg="#0b111a", highlightthickness=0)
            cv.pack(fill=tk.BOTH, expand=True)
            self.root.update_idletasks()

            w = max(960, cv.winfo_width())
            h = max(650, cv.winfo_height())
            cx = w // 2
            ground_y = h - 165

            if self.is_custom_night and self.cn_revizor >= 20 and self.cn_patience >= 20 and self.cn_power >= 20:
                end_title = "СЕКРЕТНАЯ КОНЦОВКА №4: ЛЕГЕНДА СЕННОГО РЫНКА (20/20/20)"
                end_col = "#ff79c6"
            elif self.pocket_cash >= 1200.0 and self.cash_vault >= 6500.0:
                end_title = "КОНЦОВКА №1: ТЕНЕВОЙ КОРОЛЬ ЛАРЬКА"
                end_col = "#f1c40f"
            elif self.cash_vault >= 5500.0:
                end_title = "КОНЦОВКА №2: ЧЕСТНЫЙ ТРУДЯГА СМЕНЫ"
                end_col = "#50fa7b"
            else:
                end_title = "КОНЦОВКА №3: ВЫЖИЛ НА ЧЕСТНОМ СЛОВЕ"
                end_col = "#ffb86c"

            clouds = []
            for ox, oy in [(-310, 65), (-180, 45), (120, 60), (240, 45)]:
                c1 = cv.create_oval(cx + ox, oy, cx + ox + 150, oy + 65, fill="#243447", outline="#111822", width=3)
                c2 = cv.create_oval(cx + ox + 35, oy - 18, cx + ox + 125, oy + 45, fill="#2c3e50", outline="#111822", width=3)
                clouds.extend([c1, c2])

            sun_glow = cv.create_oval(cx - 75, ground_y - 5, cx + 75, ground_y + 145, fill="#f39c12", outline="")
            sun = cv.create_oval(cx - 48, ground_y + 22, cx + 48, ground_y + 118, fill="#f9e79f", outline="#d35400", width=3)

            cv.create_polygon(
                -20, ground_y + 55, cx - 220, ground_y - 15, cx, ground_y - 35, cx + 220, ground_y - 15,
                w + 20, ground_y + 55, w + 20, h + 20, -20, h + 20,
                fill="#1e8449", outline="#0b2e19", width=4, smooth=True
            )
            cv.create_rectangle(-10, ground_y + 42, w + 10, h + 10, fill="#239b56", outline="#0b2e19", width=3)

            car_x, car_y = cx - 265, ground_y - 72
            cv.create_oval(car_x - 10, car_y + 38, car_x + 195, car_y + 54, fill="#114b29", outline="")
            cv.create_polygon(
                car_x, car_y + 36, car_x + 14, car_y + 10, car_x + 56, car_y - 16,
                car_x + 142, car_y - 16, car_x + 174, car_y + 10, car_x + 186, car_y + 36,
                fill="#922b21", outline="#1a0806", width=3
            )
            cv.create_line(car_x + 62, car_y - 11, car_x + 136, car_y - 11, fill="#e6b0aa", width=3)
            cv.create_polygon(car_x + 26, car_y + 9, car_x + 60, car_y - 10, car_x + 96, car_y - 10, car_x + 96, car_y + 9, fill="#1b2631", outline="#0d1117", width=2)
            cv.create_polygon(car_x + 102, car_y - 10, car_x + 138, car_y - 10, car_x + 164, car_y + 9, car_x + 102, car_y + 9, fill="#1b2631", outline="#0d1117", width=2)
            cv.create_polygon(car_x + 184, car_y + 18, car_x + 275, car_y + 4, car_x + 275, car_y + 44, fill="#2e865f", outline="")
            cv.create_oval(car_x + 178, car_y + 16, car_x + 188, car_y + 28, fill="#fcf3cf", outline="#1a0806", width=2)
            for wx in (car_x + 22, car_x + 132):
                cv.create_oval(wx, car_y + 20, wx + 32, car_y + 52, fill="#17202a", outline="#000000", width=3)
                cv.create_oval(wx + 8, car_y + 28, wx + 24, car_y + 44, fill="#bdc3c7", outline="#2c3e50", width=2)
            cv.create_text(car_x + 94, car_y + 22, text="ВАЗ-2109 [64]", fill="#f9e79f", font=("Tahoma", 8, "bold"))

            def draw_2d_char(x, y, shirt_col, hair_col, label_txt, lbl_col="white"):
                cv.create_oval(x - 18, y + 54, x + 18, y + 64, fill="#114b29", outline="")
                cv.create_rectangle(x - 11, y + 36, x - 2, y + 58, fill="#1c2833", outline="#0b0e11", width=2)
                cv.create_rectangle(x + 2, y + 36, x + 11, y + 58, fill="#1c2833", outline="#0b0e11", width=2)
                cv.create_oval(x - 16, y + 10, x + 16, y + 42, fill=shirt_col, outline="#0b0e11", width=3)
                cv.create_line(x - 15, y + 16, x - 24, y + 32, x - 18, y + 44, fill=shirt_col, width=7, capstyle=tk.ROUND, joinstyle=tk.ROUND, smooth=True)
                cv.create_oval(x - 22, y + 40, x - 14, y + 48, fill="#e0ac69", outline="#0b0e11", width=2)
                cv.create_oval(x - 15, y - 16, x + 15, y + 14, fill="#e0ac69", outline="#0b0e11", width=3)
                cv.create_arc(x - 15, y - 18, x + 15, y + 4, start=0, extent=180, fill=hair_col, outline="#0b0e11", width=2)
                cv.create_arc(x - 9, y - 5, x - 2, y + 2, start=0, extent=180, style=tk.ARC, outline="#0b0e11", width=2)
                cv.create_arc(x + 2, y - 5, x + 9, y + 2, start=0, extent=180, style=tk.ARC, outline="#0b0e11", width=2)
                cv.create_arc(x - 6, y + 2, x + 6, y + 10, start=180, extent=180, style=tk.ARC, outline="#0b0e11", width=2)
                cv.create_text(x, y - 28, text=label_txt, fill=lbl_col, font=("Tahoma", 9, "bold"))

            px, py = cx - 18, ground_y - 78
            yx, yy = cx + 52, ground_y - 78
            draw_2d_char(px, py, "#2c3e50", "#17202a", "Петрович", "#f1c40f")
            draw_2d_char(yx, yy, "#27ae60", "#5d4037", "Ты (Слава)", "#50fa7b")

            crowd = [
                (cx - 340, ground_y + 52, "#c0392b", "#ffffff", "Дядя Вазген"),
                (cx - 180, ground_y + 58, "#8e44ad", "#bdc3c7", "Бабушка Зина"),
                (cx + 165, ground_y + 55, "#2980b9", "#6e2c00", "Шкет с усишками"),
                (cx + 310, ground_y + 52, "#d35400", "#1c2833", "Заводчанин"),
                (cx + 435, ground_y + 58, "#f39c12", "#2c3e50", "Таксист"),
            ]
            for bx, by, scol, hcol, bname in crowd:
                draw_2d_char(bx, by, scol, hcol, bname, "white")

            cv.create_text(cx, 32, text=end_title, fill=end_col, font=("Tahoma", 15, "bold"))

            sub_y = h - 38
            sub_shadow = cv.create_text(cx + 2, sub_y + 2, text="", fill="black", font=("Tahoma", 14, "bold"), justify=tk.CENTER, width=860)
            sub_main = cv.create_text(cx, sub_y, text="", fill="white", font=("Tahoma", 14, "bold"), justify=tk.CENTER, width=860)

            def set_subtitle(txt):
                cv.itemconfig(sub_shadow, text=txt)
                cv.itemconfig(sub_main, text=txt)

            arm_tag = "petr_hand"
            key_badge = cv.create_text(px + 22, py + 24, text="", fill="#f1c40f", font=("Tahoma", 10, "bold"))

            def step_scene(stage=0, frame=0):
                if not cv.winfo_exists(): return
                if stage == 0:
                    if frame == 0:
                        self.beep("coin")
                        set_subtitle("Петрович: «Держи сперва ключи от вишнёвой девятки — теперь она твоя!»")
                    cv.delete(arm_tag)
                    shift = min(22, frame * 0.6)
                    cv.create_line(px + 14, py + 18, px + 18 + shift, py + 24, fill="#2c3e50", width=7, capstyle=tk.ROUND, smooth=True, tags=arm_tag)
                    cv.itemconfig(key_badge, text="[КЛЮЧ ОТ ВАЗ-2109]")
                    cv.coords(key_badge, px + 22 + shift, py + 8)
                    if frame < 140:
                        self.anim_id = self.root.after(16, step_scene, 0, frame + 1)
                    else:
                        step_scene(1, 0)
                elif stage == 1:
                    if frame == 0:
                        self.beep("coin")
                        set_subtitle("Петрович: «А вот и ключи от ларька у Сенного рынка! Теперь ты здесь главный!»")
                    cv.delete(arm_tag)
                    shift = min(28, frame * 0.7)
                    cv.create_line(px + 14, py + 18, px + 18 + shift, py + 20, fill="#2c3e50", width=7, capstyle=tk.ROUND, smooth=True, tags=arm_tag)
                    cv.itemconfig(key_badge, text="[КЛЮЧ ОТ ЛАРЬКА]")
                    cv.coords(key_badge, px + 25 + shift, py + 8)
                    if frame < 140:
                        self.anim_id = self.root.after(16, step_scene, 1, frame + 1)
                    else:
                        step_scene(2, 0)
                elif stage == 2:
                    if frame == 0:
                        cv.itemconfig(key_badge, text="")
                        set_subtitle("Над Сенным рынком и всем Саратовом рассеиваются тучи — наступает утро!")
                    if frame < 110:
                        for cl in clouds:
                            cv.move(cl, 4.5, -0.6)
                        cv.move(sun, 0, -1.1)
                        cv.move(sun_glow, 0, -1.1)
                        if frame == 35: cv.config(bg="#1f4e78")
                        if frame == 75: cv.config(bg="#5dade2")
                        self.anim_id = self.root.after(16, step_scene, 2, frame + 1)
                    else:
                        for cl in clouds: cv.delete(cl)
                        btn = tk.Button(
                            cv, text=">> СМОТРЕТЬ ФИНАЛЬНЫЕ ТИТРЫ СОЗДАТЕЛЯ <<",
                            bg="#1e8449", fg="white", font=("Tahoma", 11, "bold"),
                            bd=0, padx=20, pady=8, cursor="hand2", command=self.show_credits
                        )
                        cv.create_window(cx, 75, window=btn)

            step_scene(0, 0)
        # ================= ИГРОВОЙ ПРОЦЕСС =================
        def start_night(self, continue_save=False, custom=False):
            self.snd.stop_music()
            self.beep("hack")
            self.clear_box()
            self.is_custom_night = custom

            if not continue_save and not custom:
                self.night_num = 1
                self.cash_vault = 5000.00
                self.pocket_cash = 0.00
                self.max_patience = 100
                self.tips_bonus = 0.0
                self.bribe_level = 0
                self.save_progress()

            self.game_running = True
            self.hour = 23
            self.minute = 0
            self.reputation = 100
            self.checks_done = 0
            self.recent_clients = []

            self.cur_client = None
            self.patience = self.max_patience
            self.wait_pause = 2
            self.radar_warning = 0
            self.is_inspector = False
            self.inspector_timer = 0

            self.power_out = False
            self.breaker_clicks = 0
            self.phone_ringing = False
            self.phone_timer = 0
            self.energy = 100

            self.hack_active = False
            self.skim_10 = False
            self.cart = []

            self._build_game_ui()
            self.root.bind("<F5>", lambda e: self.serve_client())
            self.root.bind("<space>", lambda e: self.panic_button())
            self.root.bind("<Delete>", lambda e: self.del_item())
            self.root.bind("r", lambda e: self.pull_breaker())
            self.root.bind("R", lambda e: self.pull_breaker())
            self.root.bind("t", lambda e: self.answer_phone())
            self.root.bind("T", lambda e: self.answer_phone())
            self.root.bind("c", lambda e: self.drink_chifir())
            self.root.bind("C", lambda e: self.drink_chifir())

            self._set_idle_window("Смена у Сенного рынка началась! Следи за столиком, рубильником и мобилой...")
            self._game_tick()

        def _build_game_ui(self):
            hud = tk.Frame(self.main_box, bg="#141e2b", height=48, bd=0, highlightbackground="#283747", highlightthickness=2)
            hud.pack(fill=tk.X, padx=8, pady=(4, 2))
            hud.pack_propagate(False)

            ntxt = "CUSTOM NIGHT" if self.is_custom_night else "НОЧЬ {0}/5".format(self.night_num)
            self.l_night = tk.Label(hud, text=ntxt, fg="#ff5555" if self.hardcore_mode else "#e74c3c", bg="#141e2b", font=("Tahoma", 11, "bold"))
            self.l_night.pack(side=tk.LEFT, padx=8)

            self.l_time = tk.Label(hud, text="23:00", fg="#f1c40f", bg="#141e2b", font=("Tahoma", 11, "bold"))
            self.l_time.pack(side=tk.LEFT, padx=8)

            self.l_vault = tk.Label(hud, text="", fg="#50fa7b", bg="#141e2b", font=("Tahoma", 9, "bold"))
            self.l_vault.pack(side=tk.LEFT, padx=8)

            self.l_pocket = tk.Label(hud, text="", fg="#f39c12", bg="#141e2b", font=("Tahoma", 9, "bold"))
            self.l_pocket.pack(side=tk.LEFT, padx=8)

            self.l_rep = tk.Label(hud, text="АВТОРИТЕТ: 100%", fg="#8be9fd", bg="#141e2b", font=("Tahoma", 9, "bold"))
            self.l_rep.pack(side=tk.LEFT, padx=8)

            self.l_eng = tk.Label(hud, text="БОДРОСТЬ: 100%", fg="#a3e4d7", bg="#141e2b", font=("Tahoma", 9, "bold"))
            self.l_eng.pack(side=tk.LEFT, padx=8)

            tk.Button(hud, text="В МЕНЮ", bg="#641e16", fg="white", font=("Tahoma", 8, "bold"), bd=0, padx=8, cursor="hand2", command=self.show_main_menu).pack(side=tk.RIGHT, padx=6, pady=8)
            tk.Button(hud, text="[F11] ЭКРАН", bg="#1f618d", fg="white", font=("Tahoma", 8, "bold"), bd=0, padx=8, cursor="hand2", command=self.toggle_fullscreen).pack(side=tk.RIGHT, padx=4, pady=8)
            tk.Checkbutton(hud, text="Звук", variable=self.snd_on, bg="#141e2b", fg="white", selectcolor="#141e2b", font=("Tahoma", 8)).pack(side=tk.RIGHT, padx=4)

            w_bg = "#2b0808" if self.hardcore_mode else "#101822"
            self.win_frame = tk.Frame(self.main_box, bg=w_bg, height=102, bd=0, highlightbackground="#283747", highlightthickness=2)
            self.win_frame.pack(fill=tk.X, padx=8, pady=2)
            self.win_frame.pack_propagate(False)

            wfl = tk.Frame(self.win_frame, bg=w_bg)
            wfl.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=4)

            self.l_cname = tk.Label(wfl, text="", fg="#50fa7b", bg=w_bg, font=("Tahoma", 11, "bold"), anchor=tk.W)
            self.l_cname.pack(fill=tk.X)

            self.l_corder = tk.Label(wfl, text="", fg="#d5f5e3", bg=w_bg, font=("Tahoma", 9), anchor=tk.W, wraplength=630, justify=tk.LEFT)
            self.l_corder.pack(fill=tk.X, pady=(2, 2))

            self.l_pat = tk.Label(wfl, text="", fg="#f1c40f", bg=w_bg, font=("Tahoma", 9, "bold"), anchor=tk.W)
            self.l_pat.pack(fill=tk.X)

            wfr = tk.Frame(self.win_frame, bg=w_bg)
            wfr.pack(side=tk.RIGHT, padx=10, pady=4)

            tk.Button(wfr, text="ПОСЛАТЬ ЛЕСОМ\n(Отказ / Выгнать)", bg="#c0392b", fg="white", font=("Tahoma", 8, "bold"), bd=0, width=18, height=2, cursor="hand2", command=self.kick_client).pack(pady=(0, 3))
            tk.Button(wfr, text="ПРИНЯТЬ БАРТЕР\n(Абдурозик / Хабар)", bg="#8e44ad", fg="white", font=("Tahoma", 8, "bold"), bd=0, width=18, height=2, cursor="hand2", command=self.accept_barter).pack()

            self.desk_cv = tk.Canvas(self.main_box, bg="#2c1d16", height=74, highlightthickness=2, highlightbackground="#080b0f")
            self.desk_cv.pack(fill=tk.X, padx=8, pady=2)
            self._draw_desk_scene()

            mid = ttk.Frame(self.main_box, padding=4)
            mid.pack(fill=tk.BOTH, expand=True)

            lbox = ttk.LabelFrame(mid, text=" Текущий чек ", padding=4)
            lbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

            cols = ("name", "price", "qty", "sum")
            self.tree = ttk.Treeview(lbox, columns=cols, show="headings", style="RMK.Treeview", height=9)
            for c, h, w, anc in [("name","Товар",215,tk.W),("price","Цена",65,tk.E),("qty","Шт",45,tk.CENTER),("sum","Сумма",75,tk.E)]:
                self.tree.heading(c, text=h); self.tree.column(c, width=w, anchor=anc)
            self.tree.pack(fill=tk.BOTH, expand=True)

            tbar = ttk.Frame(lbox)
            tbar.pack(fill=tk.X, pady=(3, 0))
            self.l_ctot = tk.Label(tbar, text="ИТОГО: 0.00 руб.", font=("Tahoma", 10, "bold"), fg="#145a32")
            self.l_ctot.pack(side=tk.LEFT)
            ttk.Button(tbar, text="Удалить (Del)", command=self.del_item).pack(side=tk.RIGHT, padx=(4, 0))
            ttk.Button(tbar, text="Очистить", command=self.clear_cart).pack(side=tk.RIGHT)

            mbox = ttk.LabelFrame(mid, text=" Витрина ларька ", padding=4)
            mbox.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 6))
            self.item_btns = []
            for c, n, p, is_18 in self.cat:
                tag = " [18+]" if is_18 else ""
                lbl = "{0}{1} — {2:.0f}р".format(n, tag, p)
                b = ttk.Button(mbox, text=lbl, width=30, command=lambda c=c, n=n, p=p, a=is_18: self.add_item(c, n, p, a))
                b.pack(fill=tk.X, pady=1)
                self.item_btns.append((b, lbl))

            rbox = ttk.Frame(mid, width=245)
            rbox.pack(side=tk.RIGHT, fill=tk.Y)

            sys_f = ttk.LabelFrame(rbox, text=" Системы ларька (Интерактив) ", padding=4)
            sys_f.pack(fill=tk.X, pady=(0, 4))

            self.b_breaker = tk.Button(sys_f, text="[R] РУБИЛЬНИК: СВЕТ ЕСТЬ", bg="#d4efdf", font=("Tahoma", 8, "bold"), bd=0, cursor="hand2", command=self.pull_breaker)
            self.b_breaker.pack(fill=tk.X, pady=1)

            self.b_phone = tk.Button(sys_f, text="[T] МОБИЛА: ТИШИНА", bg="#e5e7e9", font=("Tahoma", 8, "bold"), bd=0, cursor="hand2", command=self.answer_phone)
            self.b_phone.pack(fill=tk.X, pady=1)

            self.b_chifir = tk.Button(sys_f, text="[C] ХЛЕБНУТЬ ЧИФИРА (+Бодрость)", bg="#fdebd0", font=("Tahoma", 8, "bold"), bd=0, cursor="hand2", command=self.drink_chifir)
            self.b_chifir.pack(fill=tk.X, pady=1)

            hf = ttk.LabelFrame(rbox, text=" [HACK] Черная бухгалтерия ", padding=4)
            hf.pack(fill=tk.X, pady=(0, 4))
            self.b_hack = tk.Button(hf, text="НАКРУТКА ЧЕКА x2: ВЫКЛ", bg="#e5e7e9", font=("Tahoma", 8, "bold"), bd=0, cursor="hand2", command=self.tog_hack)
            self.b_hack.pack(fill=tk.X, pady=1)
            self.b_skim = tk.Button(hf, text="ОТКАТ 20% В КАРМАН: ВЫКЛ", bg="#e5e7e9", font=("Tahoma", 8, "bold"), bd=0, cursor="hand2", command=self.tog_skim)
            self.b_skim.pack(fill=tk.X, pady=1)
            tk.Button(hf, text="[ПРОБЕЛ] ШУХЕР! СПРЯТАТЬ", bg="#f5b7b1", fg="#78281f", font=("Tahoma", 8, "bold"), bd=0, cursor="hand2", command=self.panic_button).pack(fill=tk.X, pady=(2, 0))

            sf = ttk.LabelFrame(rbox, text=" Апгрейды (за кэш в кармане) ", padding=4)
            sf.pack(fill=tk.BOTH, expand=True)
            ttk.Button(sf, text="Кофе (+20% терпения) — 150р", command=self.buy_coffee).pack(fill=tk.X, pady=1)
            ttk.Button(sf, text="Сканер (+30р чаевых) — 300р", command=self.buy_scanner).pack(fill=tk.X, pady=1)
            ttk.Button(sf, text="Подмазать ППС — 400р", command=self.buy_bribe).pack(fill=tk.X, pady=1)
            ttk.Button(sf, text="Отмыть 500р (+Авторитет)", command=self.buy_rep).pack(fill=tk.X, pady=1)

            bot = tk.Frame(self.main_box, bg="#d5d8dc", height=44, padx=8, pady=3)
            bot.pack(fill=tk.X, side=tk.BOTTOM)
            tk.Button(bot, text="[F5] ПРОБИТЬ ЧЕК И ОТПУСТИТЬ ПОКУПАТЕЛЯ", bg="#27ae60", fg="white", font=("Tahoma", 11, "bold"), bd=0, height=2, cursor="hand2", command=self.serve_client).pack(fill=tk.X)
            self._update_hud()

        def _draw_desk_scene(self):
            c = self.desk_cv
            c.delete("all")
            c.create_rectangle(0, 18, 1800, 74, fill="#4a3225", outline="#080b0f", width=2)
            c.create_line(0, 18, 1800, 18, fill="#6e4b3a", width=3)

            c.create_polygon(25, 12, 135, 12, 135, 64, 25, 64, fill="#34495e", outline="#080b0f", width=3, smooth=True)
            c.create_rectangle(35, 16, 125, 36, fill="#0b1912", outline="#50fa7b", width=2)
            c.create_text(80, 26, text="КАССА №1", fill="#50fa7b", font=("Tahoma", 8, "bold"))
            for kx in range(38, 118, 16):
                c.create_oval(kx, 42, kx + 10, 52, fill="#bdc3c7", outline="#080b0f")

            c.create_oval(165, 34, 235, 58, fill="#d4ac0d", outline="#080b0f", width=2)
            c.create_line(180, 38, 185, 52, fill="#7d6608", width=2)
            c.create_line(200, 38, 205, 52, fill="#7d6608", width=2)
            c.create_polygon(250, 24, 295, 24, 295, 60, 250, 60, fill="#e74c3c", outline="#080b0f", width=2, smooth=True)
            c.create_text(272, 42, text="ЛАПША", fill="white", font=("Tahoma", 7, "bold"))

            c.create_polygon(320, 48, 332, 40, 346, 46, 338, 58, fill="#ff79c6", outline="#080b0f", width=2, smooth=True)
            c.create_polygon(365, 32, 380, 26, 392, 36, 375, 42, fill="#8be9fd", outline="#080b0f", width=2, smooth=True)
            c.create_polygon(405, 44, 460, 44, 460, 64, 405, 64, fill="#a9dfbf", outline="#080b0f", width=2, smooth=True)
            c.create_text(432, 54, text="ПРИКОЛ 500", fill="#145a32", font=("Tahoma", 6, "bold"))

            c.create_polygon(476, 23, 604, 21, 607, 63, 474, 65, fill="#fcf3cf", outline="#080b0f", width=2, smooth=True)
            c.create_text(540, 35, text="ЧЕСТНОЕ СЛОВО", fill="#1c2833", font=("Tahoma", 8, "bold"))
            c.create_text(540, 51, text="Сенной рынок • Ларёк №7", fill="#566573", font=("Tahoma", 6, "italic"))

            self.hint_box = c.create_polygon(630, 16, 945, 16, 945, 62, 630, 62, fill="#101822", outline="#566573", width=2, smooth=True)
            self.hint_txt = c.create_text(787, 39, text="СТОЛИК: СЛЕДИ ЗА КЛИЕНТОМ", fill="#7f8c8d", font=("Tahoma", 9, "bold"))

        def _update_desk_hint(self):
            if not self.game_running: return
            if not self.cur_client or self.is_inspector or self.radar_warning > 0:
                self.desk_cv.itemconfig(self.hint_box, fill="#101822", outline="#566573")
                self.desk_cv.itemconfig(self.hint_txt, text="СТОЛИК: ОЖИДАНИЕ ПОКУПАТЕЛЯ", fill="#7f8c8d")
                return

            if self.patience <= 55:
                if self.cur_client["barter"]:
                    self.desk_cv.itemconfig(self.hint_box, fill="#4a235a", outline="#ff79c6")
                    self.desk_cv.itemconfig(self.hint_txt, text="ПОДСКАЗКА: ЭТО ПО БАРТЕРУ! -> ЖМИ БАРТЕР", fill="#ff79c6")
                else:
                    self.desk_cv.itemconfig(self.hint_box, fill="#145a32", outline="#50fa7b")
                    self.desk_cv.itemconfig(self.hint_txt, text="ПОДСКАЗКА: ЭТО ЗА НАЛИЧКУ! -> СОБЕРИ И F5", fill="#50fa7b")
            else:
                self.desk_cv.itemconfig(self.hint_box, fill="#101822", outline="#566573")
                self.desk_cv.itemconfig(self.hint_txt, text="ПОДСКАЗКА ПОЯВИТСЯ ПРИ ТЕРПЕНИИ <= 55%", fill="#aab7b8")

        def _set_idle_window(self, msg):
            w_bg = "#2b0808" if self.hardcore_mode else "#101822"
            self.win_frame.config(bg=w_bg)
            self.l_cname.config(bg=w_bg, fg="#50fa7b", text="ТИШИНА У ОКОШКА • Передышка перед следующим клиентом...")
            self.l_corder.config(bg=w_bg, fg="#aab7b8", text=msg)
            self.l_pat.config(bg=w_bg, fg="#566573", text="Статус: Ожидание шагов за дверью...")
            self._update_desk_hint()

        def pull_breaker(self):
            if not self.game_running or not self.power_out: return
            self.beep("scan")
            self.breaker_clicks += 1
            if self.breaker_clicks >= 3:
                self.power_out = False
                self.breaker_clicks = 0
                self.b_breaker.config(text="[R] РУБИЛЬНИК: СВЕТ ЕСТЬ", bg="#d4efdf", fg="black")
                for b, lbl in self.item_btns:
                    b.config(text=lbl)
                self.beep("pay")
            else:
                self.b_breaker.config(text="[R] ДЁРГАЙ ЕЩЕ! ({0}/3)".format(self.breaker_clicks))

        def answer_phone(self):
            if not self.game_running or not self.phone_ringing: return
            self.phone_ringing = False
            self.b_phone.config(text="[T] МОБИЛА: ТИШИНА", bg="#e5e7e9", fg="black")
            self.beep("pay")
            self.reputation = min(100, self.reputation + 8)
            tips = [
                "Петрович по трубе: «Молодец, что на связи! Держи +8% авторитета, скоро может пойти ревизия!»",
                "Петрович: «Я камеры у Сенного рынка проверил — порядок! Если что, жми Пробел, не пались!»",
                "Дядя Вазген звонит: «Брат, шаурма свежая, держись до утра, +8% к уважению!»"
            ]
            messagebox.showinfo("Звонок по мобиле", RNG.choice(tips))
            self._update_hud()

        def drink_chifir(self):
            if not self.game_running: return
            self.beep("coin")
            self.energy = min(100, self.energy + 35)
            self._update_hud()

        def spawn_client(self):
            if not self.game_running: return
            self.clear_cart()
            self.is_inspector = False
            w_bg = "#2b0808" if self.hardcore_mode else "#101822"
            self.win_frame.config(bg=w_bg)
            self.l_cname.config(bg=w_bg, fg="#ff5555" if self.hardcore_mode else "#50fa7b")
            self.l_corder.config(bg=w_bg, fg="#d5f5e3")
            self.l_pat.config(bg=w_bg, fg="#f1c40f")

            archetypes = [
                ("Дядя Вазген из шаурмичной напротив", "normal", ["Кола 'Добрый Вечер'", "Батон Нарезной", "Пакет-майка 'Успех'"], False, 560, [
                    "«Эй, дорогой, салам! В тандыре уголь кончается, дай по-братски: {0}!»",
                    "«Слушай, брат, соус белый закончил, гости ждут! Пробей срочно: {0}.»",
                    "«Вах, какой хороший кассир! Собери для Вазгена: {0}, потом шаурмой угощу!»"
                ]),
                ("Школьник с девственными усишками", "teen", ["Пиво 'Арктика 9'", "Энергетик 'ИСКРА ВВЕРХ'", "Сухарики 'Кирики'"], False, 1450, [
                    "«Здарова, брат! Пробей по-братски: {0}. Паспорт дома, но глянь какие усы выросли!»",
                    "«Слышь, продай {0}, мне батя сказал купить, он за углом машину греет!»",
                    "«Братан, выручай: {0}. Я уже в 9 классе, честно-честно, вот дневник!»"
                ]),
                ("Торопящийся таксист", "normal", ["Лапша 'Быстрорак'", "Кола 'Добрый Вечер'", "Энергетик 'ИСКРА ВВЕРХ'"], False, 850, [
                    "«Шеф, горю! Заказ с Сенного рынка висит, пробивай фастом: {0}!»",
                    "«Двойной тариф ночью, спать охота жуть — кидай в пакет: {0}.»"
                ]),
                ("Уставший заводчанин", "normal", ["Пельмени 'Вилкарев'", "Батон Нарезной", "Пиво 'Арктика 9'"], False, 520, [
                    "«Смена 12 часов у станка... Дай отдохнуть душе: {0}.»",
                    "«Вечер добрый, земляк. Взвесь-ка мне на ужин: {0}.»"
                ]),
                ("Мутный тип в капюшоне", "barter", ["Пиво 'Рыбалка Крепкое'", "Семечки 'От Петровича'", "Сухарики 'Кирики'"], True, 680, [
                    "«Слышь, кассир, кэша ноль, давай бартером за {0} — отдам {1}, вещь эксклюзивная!»",
                    "«Не свети в лицо! Мне бы {0}, а в залог оставлю {1}, завтра занесу бабки!»"
                ]),
                ("Бабушка Зина с 3-го подъезда", "normal", ["Молоко 2.5%", "Батон Нарезной", "Сырок 'Б.Ю. Агрокомп'"], False, 1250, [
                    "«Сынок, бессонница замучила... Подай-ка бабушке: {0}.»",
                    "«А что это у вас так темно? Пробей мне, милок: {0}, пенсию сегодня принесли.»"
                ]),
                ("Студент перед сессией", "barter", ["Лапша 'Быстрорак'", "Сосиски 'Народная цена'", "Кола 'Добрый Вечер'"], True, 1100, [
                    "«Стипендия только в пятницу, а курсач горит! Давай {0} в обмен на {1}?»",
                    "«Бро, спасаю диплом! За {0} готов отдать последнее — {1}!»"
                ]),
                ("Охранник из соседнего ТЦ", "normal", ["Шаурма от Вазгена (Сырная)", "Энергетик 'ИСКРА ВВЕРХ'", "Семечки 'От Петровича'"], False, 600, [
                    "«Коллега, ночной обход! Надо подкрепиться: {0}.»"
                ]),
                ("Геймер-стример после катки", "normal", ["Энергетик 'ИСКРА ВВЕРХ'", "Сухарики 'Кирики'", "Сырок 'Б.Ю. Агрокомп'"], False, 1020, [
                    "«Слил катку на стриме, тильт полный! Заряди меня топливом: {0}.»"
                ]),
                ("Местный блогер с камерой", "barter", ["Шаурма от Вазгена (Сырная)", "Сухарики 'Кирики'"], True, 1180, [
                    "«Всем привет, мы у Сенного рынка в самом атмосферном ларьке! Давай {0} за {1}?»"
                ]),
            ]

            pool = [a for a in archetypes if a[0] not in self.recent_clients]
            if not pool: pool = archetypes
            chosen = RNG.choice(pool)
            self.recent_clients.append(chosen[0])
            if len(self.recent_clients) > 3: self.recent_clients.pop(0)

            name, ctype, items, wants_barter, voice_pitch, phrases = chosen
            diff_lvl = (self.cn_patience // 4) if self.is_custom_night else self.night_num
            max_k = min(len(items), 1 + (diff_lvl // 2))
            cnt = RNG.randint(1, max_k)
            order_items = RNG.sample(items, cnt)
            barter_offer = RNG.choice(["1 абдурозик в шоколаде", "билет банка приколов", "старый фантик", "честное слово пацана"])

            self.cur_client = {"name": name, "type": ctype, "items": order_items, "barter": wants_barter, "offer": barter_offer}
            self.patience = self.max_patience

            template = RNG.choice(phrases)
            desc = template.format(", ".join(order_items), barter_offer) if wants_barter else template.format(", ".join(order_items))

            self.l_cname.config(text="У ОКОШКА: {0}".format(name.upper()))
            if self.talk_id: self.root.after_cancel(self.talk_id)
            self.type_speech(desc, pitch=voice_pitch, idx=0)
            self._update_hud()

        def _game_tick(self):
            if not self.game_running: return

            self.minute += 3
            if self.minute >= 60:
                self.minute -= 60
                self.hour = (self.hour + 1) % 24
                if self.hour == 8:
                    self.finish_night(win=True)
                    return

            pow_lvl = self.cn_power if self.is_custom_night else (self.night_num * 2)
            if not self.power_out and pow_lvl > 0 and RNG.random() < (0.012 + pow_lvl * 0.002):
                self.power_out = True
                self.breaker_clicks = 0
                self.beep("power")
                self.b_breaker.config(text="[R] СВЕТ ВЫБИЛО! ЖМИ 3 РАЗА!", bg="#e74c3c", fg="white")
                for b, _ in self.item_btns:
                    b.config(text="[ТЕМНО — ВКЛЮЧИ РУБИЛЬНИК]")

            if not self.phone_ringing and pow_lvl > 0 and RNG.random() < (0.015 + pow_lvl * 0.0015):
                self.phone_ringing = True
                self.phone_timer = 7
                self.beep("ring")
                self.b_phone.config(text="[T] ЗВОНИТ ПЕТРОВИЧ! ОТВЕТЬ!", bg="#f1c40f", fg="black")

            if self.phone_ringing:
                self.phone_timer -= 1
                if self.phone_timer <= 0:
                    self.phone_ringing = False
                    self.reputation -= 8
                    self.b_phone.config(text="[T] МОБИЛА: ПРОПУЩЕН (-8%)", bg="#e5e7e9", fg="#c0392b")

            self.energy = max(0, self.energy - 1)
            if self.energy <= 0:
                self.reputation -= 1

            if self.is_inspector:
                self.inspector_timer -= 1
                self.l_pat.config(text="До ухода конвоя: {0} сек. (Жми ПРОБЕЛ, если включены читы!)".format(self.inspector_timer))
                if self.inspector_timer <= 0:
                    if self.hack_active or self.skim_10:
                        self.beep("alarm")
                        fine = 1200.00 + (self.night_num * 200)
                        self.cash_vault -= fine
                        self.reputation -= 30
                        self.hack_active = False
                        self.skim_10 = False
                        self._upd_hack_btns()
                        messagebox.showerror("СПАЛИЛСЯ!", "Конвой нашел левую прошивку в кассе!\nШтраф: -{0:.0f} руб. и -30% авторитета!".format(fine))
                    else:
                        self.beep("pay")
                        self.reputation = min(100, self.reputation + 10)
                    self.is_inspector = False
                    self.wait_pause = 3
                    self._set_idle_window("Ревизор уехал. Можно выдохнуть...")

            elif self.radar_warning > 0:
                self.radar_warning -= 1
                self.beep("radar")
                self.win_frame.config(bg="#4d3800")
                self.l_cname.config(bg="#4d3800", fg="#f1c40f", text="[!] СИГНАЛИЗАЦИЯ: ПО КАМЕРАМ ИДЕТ КОНВОЙ РЕВИЗОРОВ!")
                self.l_corder.config(bg="#4d3800", fg="white", text="Подготовка к проверке через {0} сек... Спрячь читы на [ПРОБЕЛ]!".format(self.radar_warning))
                self.l_pat.config(bg="#4d3800", fg="#ff5555", text="ТРЕВОГА! ШАГИ У ДВЕРИ!")
                if self.radar_warning <= 0:
                    self.is_inspector = True
                    self.inspector_timer = 5
                    self.beep("alarm")
                    self.win_frame.config(bg="#4a0808")
                    self.l_cname.config(bg="#4a0808", fg="#ff3333", text="!!! РЕВИЗОР И КОНВОЙ У ОКОШКА !!!")
                    self.l_corder.config(bg="#4a0808", fg="white", text="Идет сканирование кассы! Не дергайся и не включай накрутку!")

            elif self.wait_pause > 0:
                self.wait_pause -= 1
                if self.wait_pause <= 0:
                    rev_lvl = self.cn_revizor if self.is_custom_night else (self.night_num * 3 + (4 if self.hardcore_mode else 0))
                    insp_chance = max(0.05, (0.08 + rev_lvl * 0.015) - self.bribe_level * 0.04)
                    if self.checks_done > 1 and rev_lvl > 0 and RNG.random() < insp_chance:
                        self.radar_warning = 3
                    else:
                        self.spawn_client()

            elif self.cur_client:
                pat_lvl = self.cn_patience if self.is_custom_night else (self.night_num * 2 + (3 if self.hardcore_mode else 0))
                drain = max(1, 1 + (pat_lvl // 6))
                self.patience -= drain
                if self.patience <= 0:
                    self.beep("err")
                    self.reputation -= 12
                    self.cur_client = None
                    self.clear_cart()
                    self.wait_pause = 3
                    self._set_idle_window("Покупатель не дождался и ушел ругаясь (-12% авторитета).")

            self._update_hud()
            self._update_desk_hint()
            if self.reputation <= 0 or self.cash_vault < 0:
                self.finish_night(win=False)
                return

            self.timer_id = self.root.after(1000, self._game_tick)

        def _update_hud(self):
            if not self.game_running: return
            self.l_time.config(text="{0:02d}:{1:02d}".format(self.hour, self.minute))
            self.l_vault.config(text="КАССА: {0:.2f} р.".format(self.cash_vault))
            self.l_pocket.config(text="КАРМАН: {0:.2f} р.".format(self.pocket_cash))
            self.l_rep.config(text="АВТОРИТЕТ: {0}%".format(self.reputation))
            self.l_eng.config(text="БОДРОСТЬ: {0}%".format(self.energy), fg="#ff5555" if self.energy < 25 else "#a3e4d7")
            if not self.is_inspector and self.radar_warning <= 0 and self.cur_client:
                bars = max(0, int(self.patience / 10))
                self.l_pat.config(text="Терпение клиента: {0}{1} {2}%".format("●" * bars, "○" * (10 - bars), max(0, self.patience)))

        def add_item(self, code, name, price, is_18=False):
            if not self.game_running or self.is_inspector or not self.cur_client: return
            if self.power_out:
                self.beep("err")
                messagebox.showwarning("ТЕМНО В ЛАРЬКЕ!", "Выбило пробки! Сначала нажми [R] РУБИЛЬНИК 3 раза!")
                return
            self.beep("scan")
            for it in self.cart:
                if it["name"] == name:
                    it["qty"] += 1; self._refresh_cart(); return
            self.cart.append({"name": name, "price": price, "qty": 1, "is_18": is_18})
            self._refresh_cart()

        def del_item(self):
            if self.cart:
                self.cart.pop(); self.beep("scan"); self._refresh_cart()

        def clear_cart(self):
            self.cart = []; self._refresh_cart()

        def _calc_cart(self):
            s = sum(i["price"] * i["qty"] for i in self.cart)
            if self.hack_active: s *= 2.0
            if self.hardcore_mode: s *= 2.0
            return s

        def _refresh_cart(self):
            for r in self.tree.get_children(): self.tree.delete(r)
            mult = (2.0 if self.hack_active else 1.0) * (2.0 if self.hardcore_mode else 1.0)
            for it in self.cart:
                p = it["price"] * mult
                self.tree.insert("", tk.END, values=(it["name"], "{0:.2f}".format(p), it["qty"], "{0:.2f}".format(p * it["qty"])))
            self.l_ctot.config(text="ИТОГО: {0:.2f} руб.".format(self._calc_cart()))

        def serve_client(self):
            if not self.game_running or self.is_inspector or not self.cur_client or not self.cart:
                self.beep("err"); return

            cart_names = [i["name"] for i in self.cart]
            wanted = self.cur_client["items"]
            if sorted(cart_names) != sorted(wanted):
                self.beep("err")
                self.reputation -= 10
                messagebox.showwarning("Не тот заказ!", "Покупатель орет: 'Я просил: {0}, а ты мне что пробил?!'".format(", ".join(wanted)))
                self.cur_client = None; self.clear_cart(); self.wait_pause = 3
                self._set_idle_window("Клиент ушел недовольный. Ждем следующего...")
                return

            tot = self._calc_cart()
            self.beep("pay")
            self.checks_done += 1
            hc_mult = 2.0 if self.hardcore_mode else 1.0

            if self.cur_client["type"] == "teen":
                self.pocket_cash += 150.00 * hc_mult
                self.cash_vault += tot
                self.reputation -= 10
                messagebox.showinfo("Подпольная сделка", "Шкет доволен! +{0:.0f} руб. за риск упали тебе в карман (-10% авторитета).".format(150.0 * hc_mult))
            else:
                if self.skim_10:
                    sk = round(tot * 0.20, 2)
                    self.pocket_cash += sk
                    self.cash_vault += (tot - sk)
                else:
                    self.cash_vault += tot
                self.pocket_cash += self.tips_bonus * hc_mult
                self.reputation = min(100, self.reputation + 5)

            self.cur_client = None
            self.clear_cart()
            self.wait_pause = RNG.randint(3, 5)
            self._set_idle_window("Чек пробит! Следующий покупатель подойдет через пару секунд...")

        def kick_client(self):
            if not self.game_running or self.is_inspector or not self.cur_client: return
            self.beep("scan")
            if self.cur_client["type"] == "teen" or self.cur_client["barter"]:
                self.reputation = min(100, self.reputation + 10)
            else:
                self.reputation -= 15
            self.cur_client = None; self.clear_cart(); self.wait_pause = 3
            self._set_idle_window("Ты выставил клиента за дверь. Передышка...")

        def accept_barter(self):
            if not self.game_running or self.is_inspector or not self.cur_client: return
            if not self.cur_client["barter"]:
                self.beep("err")
                messagebox.showinfo("Касса", "Этот клиент платит деньгами! Собери заказ и жми [F5].")
                return
            self.beep("coin")
            bonus = 90.0 * (2.0 if self.hardcore_mode else 1.0)
            self.pocket_cash += bonus
            self.reputation += 5
            messagebox.showinfo("ФНС-Бартер", "Ты забрал '{0}' себе в карман (+{1:.0f} руб. к оценке хабара)!".format(self.cur_client["offer"], bonus))
            self.cur_client = None; self.clear_cart(); self.wait_pause = 3
            self._set_idle_window("Бартер спрятан под прилавок. Ждем следующего...")

        def tog_hack(self):
            self.hack_active = not self.hack_active
            self.beep("hack"); self._upd_hack_btns(); self._refresh_cart()

        def tog_skim(self):
            self.skim_10 = not self.skim_10
            self.beep("hack"); self._upd_hack_btns()

        def panic_button(self):
            if self.hack_active or self.skim_10:
                self.hack_active = False
                self.skim_10 = False
                self.beep("scan")
                self._upd_hack_btns()
                self._refresh_cart()

        def _upd_hack_btns(self):
            self.b_hack.config(text="НАКРУТКА ЧЕКА x2: {0}".format("ВКЛ" if self.hack_active else "ВЫКЛ"), bg="#f5b7b1" if self.hack_active else "#e5e7e9")
            self.b_skim.config(text="ОТКАТ 20% В КАРМАН: {0}".format("ВКЛ" if self.skim_10 else "ВЫКЛ"), bg="#f5b7b1" if self.skim_10 else "#e5e7e9")

        def buy_coffee(self):
            if self.pocket_cash >= 150:
                self.pocket_cash -= 150; self.max_patience += 20; self.beep("coin"); self._update_hud()
                messagebox.showinfo("Апгрейд", "Кофе выпит! Терпение покупателей увеличено.")
            else: self.beep("err")

        def buy_scanner(self):
            if self.pocket_cash >= 300:
                self.pocket_cash -= 300; self.tips_bonus += 30; self.beep("coin"); self._update_hud()
                messagebox.showinfo("Апгрейд", "Турбо-сканер установлен! +30 руб. чаевых с каждого чека.")
            else: self.beep("err")

        def buy_bribe(self):
            if self.pocket_cash >= 400:
                self.pocket_cash -= 400; self.bribe_level += 1; self.beep("coin"); self._update_hud()
                messagebox.showinfo("Апгрейд", "Вопрос решен! Шанс конвоя ревизоров снижен.")
            else: self.beep("err")

        def buy_rep(self):
            if self.pocket_cash >= 500:
                self.pocket_cash -= 500; self.cash_vault += 500; self.reputation = min(100, self.reputation + 25)
                self.beep("coin"); self._update_hud()
                messagebox.showinfo("Апгрейд", "500 руб. закинуты в кассу, авторитет восстановлен!")
            else: self.beep("err")

        def finish_night(self, win=True):
            self.game_running = False
            if win:
                self.beep("coin")
                if self.is_custom_night:
                    self.save_progress()
                    self.show_ending_scene()
                elif self.night_num < 5:
                    completed = self.night_num
                    self.night_num += 1
                    self.save_progress()
                    messagebox.showinfo(
                        "НОЧЬ {0} ПРОЙДЕНА!".format(completed),
                        "Наступило 08:00 утра у Сенного рынка! Прогресс автоматически сохранен.\n\n"
                        "В кассе Петровича: {0:.2f} руб.\n"
                        "В твоем кармане: {1:.2f} руб.\n\n"
                        "Готовься к Ночи {2} из 5!".format(self.cash_vault, self.pocket_cash, self.night_num)
                    )
                    self.show_main_menu()
                else:
                    self.night_num = 1
                    self.save_progress()
                    self.show_ending_scene()
            else:
                self.beep("alarm")
                messagebox.showerror(
                    "СМЕНА ПРОВАЛЕНА!",
                    "Петрович в ярости: касса ушла в минус или авторитет упал до нуля!\nПопробуй переиграть эту ночь из меню."
                )
                self.show_main_menu()

    if __name__ == "__main__":
        root = tk.Tk()
        app = SdachiNeBudetGame(root)
        root.mainloop()

except Exception:
    err = traceback.format_exc()
    with open("Sdachi_crash.log", "w") as f:
        f.write(err)
    try:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка запуска", err)
    except Exception:
        pass
# === КОНЕЦ ФАЙЛА ===
