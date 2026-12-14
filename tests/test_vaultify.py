import shutil
import tempfile
import unittest
import threading
from pathlib import Path
from unittest.mock import patch

import main
from ui_runtime import Viewport, WindowTasks
from backend import Role, VaultifySystem, caesar_encrypt


class WindowTests(unittest.TestCase):
    def test_viewport_alignment(self):
        for width, height in [(800,450), (1280,720), (1920,1080), (1920,1200), (2560,1080), (0,0)]:
            view = Viewport.fit(width, height)
            for x, y in [(0,0), (640,360), (1150,620), (1280,720)]:
                px, py = view.pointer(view.left+x*view.scale, view.top+y*view.scale)
                self.assertAlmostEqual(px, x)
                self.assertAlmostEqual(py, y)

    def test_work_waits_for_frame_and_completes_on_ui_thread(self):
        tasks = WindowTasks()
        self.addCleanup(tasks.close)
        started, release = threading.Event(), threading.Event()
        self.addCleanup(release.set)
        delivered = []
        def work():
            started.set()
            release.wait(3)
            return threading.get_ident()
        def done(worker_id):
            delivered.append((worker_id, threading.get_ident()))
        tasks.start("Processing", done, work)
        self.assertFalse(started.is_set())
        tasks.dispatch()
        self.assertTrue(started.wait(2))
        tasks.start("Duplicate", self.fail, work)
        tasks.poll(self.fail)
        self.assertEqual(tasks.label, "Processing")
        self.assertFalse(delivered)
        release.set()
        tasks.future.result(timeout=3)
        tasks.poll(self.fail)
        self.assertNotEqual(delivered[0][0], threading.get_ident())
        self.assertEqual(delivered[0][1], threading.get_ident())
        self.assertFalse(tasks.label)

    def test_worker_failure_allows_retry(self):
        tasks = WindowTasks()
        self.addCleanup(tasks.close)
        errors = []
        tasks.start("Save", self.fail, int, "not a number")
        tasks.dispatch()
        tasks.future.exception(timeout=2)
        with self.assertLogs(level="ERROR"):
            tasks.poll(errors.append)
        self.assertEqual(errors, ["Save"])
        tasks.start("Retry", errors.append, int, "1")
        tasks.dispatch()
        tasks.future.result(timeout=2)
        tasks.poll(self.fail)
        self.assertEqual(errors, ["Save", 1])

    def test_empty_state_moves_all_four_sprites(self):
        with patch.dict(vars(main), dict(draw_ellipse=lambda *a: None, draw_sparkle_4pt=lambda *a: None,
                                         draw_ui_text=lambda *a: None, measure_text_ex=lambda *a: main.Vector2(50,10))):
            with patch.object(main, "draw_sprite_key") as draw:
                for t in (0, .4):
                    main.draw_empty(None, {}, t, 0, 0, 530, 310, "Try another query.")
                self.assertEqual(draw.call_count, 8)
                self.assertEqual({c.args[1] for c in draw.call_args_list}, {"blossom","bubbles","buttercup","mojo"})
                for first, second in zip(draw.call_args_list[:4], draw.call_args_list[4:]):
                    self.assertNotEqual(first.args[2:4], second.args[2:4])

    def test_character_scan_and_loader_animate_sprites(self):
        noop = lambda *a, **kw: None
        stubs = {name: noop for name in vars(main) if name.startswith("draw_") and name not in ("draw_character_scan_overlay", "draw_skeleton")}
        stubs["measure_text_ex"] = lambda *a: main.Vector2(50, 10)
        with patch.dict(vars(main), stubs):
            with patch.object(main, "draw_sprite_key") as draw:
                for t in (0.0, 0.35):
                    main.draw_character_scan_overlay(None, {}, "Running Demo Security Scan", "scan", 0.45, t, 246, 60, 1034, 630)
                self.assertEqual(draw.call_count, 8)
                self.assertEqual({c.args[1] for c in draw.call_args_list}, {"blossom", "bubbles", "buttercup", "mojo"})
                for first, second in zip(draw.call_args_list[:4], draw.call_args_list[4:]):
                    self.assertNotEqual(first.args[2:4], second.args[2:4])
                draw.reset_mock()
                main.draw_character_scan_overlay(None, {}, "Scanning blossom -> ServerRoom", "check", 0.4, 0.2, 700, 300, 400, 220, role_key="blossom")
                self.assertEqual(draw.call_count, 1)
                self.assertEqual(draw.call_args.args[1], "blossom")
                draw.reset_mock()
                main.draw_skeleton(None, "Loading Vaultify", 0.3, 190, 94, 900, sprites={})
                self.assertEqual({c.args[1] for c in draw.call_args_list}, {"blossom", "bubbles", "buttercup", "mojo"})


class SimulatorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        data = Path(main.BASE_DIR) / "data"
        for name in ("permissions.txt", "rules.txt", "requests.txt"):
            shutil.copyfile(data / name, self.path / name)
        shutil.copytree(data / "demo", self.path / "demo")
        self.s = VaultifySystem(self.path)
        self.s.users_path.write_text("".join(
            f"U{i:03d},name{i},{caesar_encrypt('example')},{role.name},0\n"
            for i, role in enumerate(list(Role) * 3, 1)), encoding="utf-8")
        self.assertEqual(main.ensure_system_data_loaded(self.s), (12, 0, 5, 0))
        self.admin, self.manager, self.employee, self.guest = self.s.users[:4]

    def test_register_reload_login_and_reset(self):
        s = self.s
        self.assertTrue(s.register_user("", "New User", "p,| 42!", Role.GUEST, self.admin)[0])
        self.assertNotIn("p,| 42!", s.users_path.read_text())
        main.ensure_system_data_loaded(s)
        self.assertEqual(s.authenticate("new user", "p,| 42!", Role.GUEST)[0].user_id, "U013")
        self.assertTrue(s.edit_user(12, "New User", Role.GUEST, s.users[0], "replacement")[0])
        self.assertIsNone(s.authenticate("New User", "p,| 42!")[0])
        self.assertIsNotNone(s.authenticate("New User", "replacement")[0])

    def test_invalid_and_unauthorized(self):
        s = self.s
        for name, password in (("", "a"), ("Name1", "a"), ("test", " "), ("a|b", "a"), ("test", "a"*65)):
            self.assertFalse(s.register_user("", name, password, Role.GUEST, self.admin)[0])
        for actor in (None, self.manager, self.guest):
            self.assertFalse(s.register_user("", "new", "abc", Role.ADMIN, actor)[0])
            self.assertFalse(s.edit_user(1, "new", Role.ADMIN, actor)[0])
            self.assertFalse(s.reset_attempts(actor))
        self.assertFalse(s.change_role(0, Role.GUEST, self.admin))
        self.assertIsNone(s.check_access(0, 0, self.guest)[0])
        self.assertEqual(len(main.access_candidates(s, self.employee, "")), 1)
        self.assertFalse(s.history)

    def test_lock_and_persisted_reset(self):
        s = self.s
        for _ in range(3):
            self.assertIsNone(s.authenticate("name4", "incorrect")[0])
        s.load_users()
        self.assertTrue(s.users[3].locked)
        self.assertIsNone(s.authenticate("name4", "example")[0])
        self.assertFalse(s.check_access(3, 4, s.users[0])[0])
        self.assertTrue(s.reset_attempts(s.users[0]))
        s.load_users()
        self.assertFalse(s.users[3].locked)
        self.assertIsNotNone(s.authenticate("name4", "example")[0])
        self.assertIn("pbkdf2_sha256$", s.users[3].password_enc)

    def test_matrix_and_saved_results(self):
        s = self.s
        for i, bits in enumerate(["11111", "01111", "00011", "00001"]):
            # Check allowed resources before denials can trigger the risk lock.
            for j, bit in reversed(list(enumerate(bits))):
                self.assertIs(s.check_access(i, j, self.admin)[0], bit == "1")
        main.ensure_system_data_loaded(s)
        self.assertEqual(len(s.history), 20)
        self.assertEqual(len(main.history_rows(s, 0, False, "ALL")[0]), 20)
        self.assertEqual(main.get_dashboard_counts(s)[4], 8)
        self.assertEqual(s.locked_ids(), [3, 4])
        self.assertTrue(s.export_security_report().startswith("Exported"))
        report = (self.path / "security_report.txt").read_text()
        self.assertIn("Total Requests:     20", report)
        self.assertIn("PRIVILEGE_PROBING", report)
        self.assertNotIn("pbkdf2", report)
        s.insertion_sort("risk")
        self.assertGreaterEqual(s.users[0].risk_score, 10)

    def test_demo_filters_clear_restore(self):
        s = self.s
        rows, demo = main.history_rows(s, 0, False, "ALL")
        self.assertTrue(demo)
        self.assertEqual(len(rows), 3)
        self.assertFalse(s.history_path.exists())
        self.assertFalse(main.history_rows(s, 0, True, "ALL")[0])
        s.history_path.write_text("2026-01-01 10:00:00 | name1 | PublicLobby | GRANTED")
        s.load_history()
        s.check_access(3, 0, self.admin)
        s.load_history()
        self.assertEqual(len(main.history_rows(s, 1, True, "DENIED")[0]), 1)
        self.assertEqual(len(main.history_rows(s, 0, False, "GRANTED")[0]), 1)
        self.assertEqual(main.history_rows(s, 0, False, "ALL")[0][0].user_id, "U004")

    def test_bad_log_and_failed_writes(self):
        s = self.s
        s.history_path.write_bytes(b"invalid\xff\n")
        s.load_history()
        self.assertTrue(s.history_error)
        self.assertFalse(main.history_rows(s, 0, False, "ALL")[1])
        s.history_path = self.path
        self.assertIsNone(s.check_access(0, 0, self.admin)[0])
        self.assertFalse(s.history)
        with patch.object(s, "save_users", side_effect=OSError):
            self.assertFalse(s.register_user("", "temp", "example", Role.GUEST, self.admin)[0])
            self.assertEqual(len(s.users), 12)

    def test_search_and_selection_after_sort(self):
        self.s.insertion_sort("role")
        self.assertEqual(main.access_candidates(self.s, self.admin, "U012")[0][1].username, "name12")
        self.assertEqual(self.s.binary_search_by_id("U012").username, "name12")
        self.assertIsNone(self.s.binary_search_by_id("invalid12"))

    def test_batch_isolated(self):
        s = self.s
        before = s.users_path.read_bytes()
        self.assertTrue(s.run_demo().startswith("Exported"))
        report = (self.path / "demo_report.txt").read_text()
        for value in ["Total Requests:     25", "Total Alerts:       4", "Total Locked Users: 1",
                      "OFF_HOURS", "PRIVILEGE_PROBING", "REPEATED_DENIALS",
                      "U001    Aster", "U004    Dew", "- ID U004 (Dew)"]:
            self.assertIn(value, report)
        self.assertEqual(main.file_preview(s, 2, [])[1][0][2], "U001")
        self.assertEqual((self.path / "demo/locked_users.txt").read_text().strip(), "4")
        self.assertEqual(s.users_path.read_bytes(), before)
        self.assertFalse(s.history_path.exists())

    def test_risk_enforcement_and_review(self):
        s = self.s
        for j in range(3):
            self.assertFalse(s.check_access(3, j, self.admin)[0])
        self.assertTrue(s.lookup_lock("U004"))
        self.assertFalse(s.lookup_lock("1"))
        self.assertIsNone(s.lookup_lock("99bad"))
        self.assertEqual((self.path / "locked_users.txt").read_text().strip(), "4")
        self.assertFalse(s.check_access(3, 4, self.admin)[0])
        main.ensure_system_data_loaded(s)
        self.assertIsNone(s.authenticate("name4", "example")[0])
        self.assertFalse(s.review_risk(s.users[1]))
        self.assertTrue(s.review_risk(s.users[0]))
        main.ensure_system_data_loaded(s)
        self.assertEqual(len(s.history), 4)
        self.assertFalse(s.lookup_lock("4"))
        self.assertTrue(s.check_access(3, 4, s.users[0])[0])
        self.assertEqual(sum(map(sum, s.heatmap)), 5)

    def test_file_diagnostics_and_missing_rules(self):
        s = self.s
        with s.users_path.open("a") as f:
            f.write("U999,bad,example,UNKNOWN,0\n")
        s.permissions_path.write_text(s.permissions_path.read_text().rstrip() + "\nServerRoom,1,0,0,0\n")
        (self.path / "requests.txt").write_text("12:00:00,4,PublicLobby\n24:00:00,4,PublicLobby\n"
            "01:00:00,-1,ServerRoom\n01:00:00,1234567890123456789,ServerRoom\n")
        (self.path / "rules.txt").write_text("OFF_HOURS 6 6 HIGH\n")
        self.assertEqual(main.ensure_system_data_loaded(s), (12,1,5,1))
        for name, line in [("users",13),("permissions",6),("requests",2),("rules",1)]:
            self.assertIn(f"line {line} ", s.issues[name+".txt"][0])
        self.assertEqual(len(s.requests), 1)
        self.assertIsNone(s.check_access(0, 0, s.users[0])[0])
        empty = VaultifySystem(self.path / "empty")
        self.assertEqual(main.ensure_system_data_loaded(empty), (0,0,0,0))
        self.assertIn("missing", empty.issues["rules.txt"][0])

    def test_gui_batch_and_skips(self):
        s = self.s
        (self.path / "requests.txt").write_text("01:00:00,U004,ServerRoom\n02:00:00,111,PUBLIC_NOTICES\n"
            "13:00:00,4,PublicLobby\nbad time,3,ServerRoom\n")
        s.load_inputs()
        self.assertTrue(s.process_batch(False).startswith("Exported"))
        self.assertEqual([r.granted for r in s.batch.history], [False, True])
        self.assertIn("line 2 ", s.issues["batch"][0])
        self.assertIn("line 4 ", s.issues["requests.txt"][0])
        self.assertEqual(s.batch.heatmap[4][0], 1)
        self.assertEqual(s.batch.heatmap[0][3], 1)
        self.assertEqual(len((self.path / "batch_history.txt").read_text().splitlines()), 2)
        self.assertFalse(s.history)
        self.assertEqual(s.batch.alerts[0][3], "OFF_HOURS")

    def test_replay_uses_current_permissions_without_touching_history(self):
        s = self.s
        self.assertEqual(s.request_matches(), 25)
        self.assertTrue(s.check_access(3, 4, self.admin)[0])
        original = s.history_path.read_bytes()
        s.permission_matrix[Role.GUEST.value][4] = 0
        self.assertTrue(s.process_batch(False, replay=True).startswith("Exported"))
        self.assertEqual(s.batch_filename, "replay_report.txt")
        self.assertFalse(s.batch.history[0].granted)
        self.assertEqual(s.batch.history[0].timestamp, s.history[0].timestamp)
        self.assertEqual(s.history_path.read_bytes(), original)
        self.assertTrue(s.history[0].granted)
        self.assertFalse((self.path / "batch_history.txt").exists())

    def test_reload_preserves_last_run_and_rejects_incomplete_data(self):
        s = self.s
        self.assertTrue(s.run_demo().startswith("Exported"))
        batch = s.batch
        s.requests = [(1, "09:00:00", 999999, "PUBLIC_NOTICES")]
        self.assertIn("No requests match", s.process_batch(False))
        self.assertIs(s.batch, batch)
        (self.path / "requests.txt").write_text("09:00:00,U001,PublicLobby\n")
        new = main.reload_files(s)
        self.assertIsNot(new, s)
        self.assertIs(new.batch, batch)
        self.assertEqual(new.request_matches(), 1)
        self.assertEqual(new.batch_filename, "demo_report.txt")
        self.assertEqual(len(new.batch.history), 25)
        self.assertFalse(new.reload_errors)
        for name, bad in [("users.txt", ""), ("permissions.txt", "invalid"),
                          ("requests.txt", ""), ("rules.txt", "UNKNOWN 3 4 HIGH")]:
            path = self.path / name
            previous = path.read_bytes()
            path.write_text(bad)
            self.assertIs(main.reload_files(new), new)
            self.assertTrue(any(name in issue for issue in new.reload_errors))
            self.assertEqual(len(new.users), 12)
            self.assertEqual(len(new.resources), 5)
            self.assertEqual(len(new.rules), 3)
            self.assertIs(new.batch, batch)
            path.write_bytes(previous)
        self.assertFalse(main.reload_files(new).reload_errors)

    def test_missing_history_does_not_erase_loaded_checks(self):
        self.s.check_access(0, 0, self.admin)
        self.s.history_path.rename(self.path / "history.backup")
        self.assertIs(main.reload_files(self.s), self.s)
        self.assertTrue(self.s.reload_errors)
        self.assertEqual(len(self.s.history), 1)

    def test_gui_flow(self):
        # Run the event loop on synthetic data with rendering and input devices stubbed.
        tasks = WindowTasks()
        self.addCleanup(tasks.close)
        actions = [(600,600), (0,0), (310,222), (500,420,"name1"), (500,490,"example"),
                   (490,540), (500,260), (600,260), (710,260), (720,570), (600,610),
                   (0,0), (80,155), (320,180), (480,265,"NewUser"), (320,310,"example2"),
                   (1100,265), (80,210), (900,320), (80,310), (1060,130), (310,130), (620,130), (620,130),
                   (80,360), (80,410), (80,460), (80,260), (80,110),
                   (80,505), (320,210), (80,552), (80,605), (80,155), (840,180),
                   (80,460), (1160,132), (80,505), (670,210), (80,460), (800,200)]
        rendered, chars = [], []
        def next_frame():
            # Complete a real background job before sending the next synthetic input.
            # Capture its follow-up frame alongside the action that triggered it.
            if tasks.future is not None:
                tasks.future.result(timeout=10)
                if rendered:
                    main.is_mouse_button_pressed = lambda _: False
                    return False
            if not actions:
                return True
            x, y, *value = actions.pop(0)
            rendered.append([])
            chars[:] = list(map(ord, value[0])) if value else []
            main.get_mouse_position = lambda: main.Vector2(x * 1.5, y * 1.5 + (0 if len(rendered) >= 13 else 60))
            main.is_mouse_button_pressed = lambda _: x > 0
            return False
        def noop(*args, **kwargs):
            pass
        stubs = {name: noop for name in vars(main) if name.startswith("draw_") and name not in ("draw_styled_button", "draw_records", "draw_heatmap")}
        for name in ("init_window set_config_flags set_target_fps hide_cursor gui_set_font gui_set_style "
                     "set_window_min_size begin_mode_2d end_mode_2d begin_scissor_mode end_scissor_mode "
                     "begin_drawing end_drawing clear_background show_cursor close_window").split():
            stubs[name] = noop
        stubs.update(VaultifySystem=lambda: self.s, window_should_close=next_frame,
                     get_screen_width=lambda: 1920, get_screen_height=lambda: 1200,
                     load_clean_ui_font=main.Font, prepare_character_sprites=dict,
                     get_frame_time=lambda: 10 if len(rendered) in (2,12) else 0.01,
                     generate_captcha_challenge=lambda: ("a","A",["a"]*3+["b"]*6),
                     get_char_pressed=lambda: chars.pop(0) if chars else 0,
                     is_key_pressed=lambda _: False, is_key_pressed_repeat=lambda _: False,
                     get_mouse_wheel_move=lambda: 0, measure_text_ex=lambda *args: main.Vector2(10,10),
                     draw_ui_text=lambda font, text, *args, **kwargs: rendered[-1].append(text))
        with patch.dict(vars(main), stubs):
            main.main(tasks)
        self.assertIn("Adding NewUser...", rendered[16])
        self.assertIn("NewUser", rendered[16])
        self.assertTrue(any("U013 - NewUser" in t for t in rendered[17]))
        self.assertIn("ACCESS DENIED", rendered[18])
        self.assertIn("NewUser", rendered[19])
        self.assertNotIn("NewUser", rendered[20])
        self.assertIn("NewUser", rendered[21])
        self.assertNotIn("Demo data", rendered[21])
        self.assertIn("NewUser", rendered[22])
        self.assertIn("NewUser", rendered[23])
        self.assertEqual(len(main.SIDEBAR_TABS), 11)
        self.assertIn("25 loaded", rendered[26])
        self.assertIn("Run User File", rendered[29])
        self.assertIn("Replay History", rendered[29])
        self.assertIn("SYSTEM_SETTINGS", rendered[30])
        self.assertIn("Access Heatmap", rendered[31])
        self.assertIn("PUBLIC_NOTICES", rendered[31])
        self.assertIn("Check Lock by ID", rendered[33])
        self.assertIn("13 loaded", rendered[36])
        self.assertTrue(any(t.startswith("Reloaded 13 users") for t in rendered[36]))
        self.assertIn("SYSTEM_SETTINGS", rendered[37])
        self.assertIn("NewUser", rendered[38])
        self.assertIn("Resource", rendered[40])
        self.assertFalse(any("pbkdf2" in t for frame in rendered for t in frame))
        self.assertFalse(any("example2" in t for frame in rendered for t in frame))

    def test_check_access_pagination(self):
        tasks = WindowTasks()
        self.addCleanup(tasks.close)
        # Sign in, open Check Access (1 of 12), step Next -> 2 of 12 -> 3 of 12, then Previous -> 2 of 12 -> 1 of 12.
        actions = [(600,600), (0,0), (310,222), (500,420,"name1"), (500,490,"example"),
                   (490,540), (500,260), (600,260), (710,260), (720,570), (600,610),
                   (0,0), (80,210), (0,0), (630,645), (0,0), (630,645), (0,0), (320,645), (0,0), (320,645), (0,0)]
        rendered, chars = [], []
        sc = 974 / 720
        left_intro = (1920 - 1280 * sc) / 2
        def next_frame():
            if tasks.future is not None:
                tasks.future.result(timeout=10)
                if rendered:
                    main.is_mouse_button_pressed = lambda _: False
                    return False
            if not actions:
                return True
            x, y, *value = actions.pop(0)
            rendered.append([])
            chars[:] = list(map(ord, value[0])) if value else []
            in_app = len(rendered) >= 13
            main.get_mouse_position = lambda: main.Vector2((0 if in_app else left_intro) + x * sc, y * sc)
            main.is_mouse_button_pressed = lambda _: x > 0
            return False
        def noop(*args, **kwargs):
            pass
        stubs = {name: noop for name in vars(main) if name.startswith("draw_") and name not in ("draw_styled_button", "draw_records", "draw_heatmap")}
        for name in ("init_window set_config_flags set_target_fps hide_cursor gui_set_font gui_set_style "
                     "set_window_min_size begin_mode_2d end_mode_2d begin_scissor_mode end_scissor_mode "
                     "begin_drawing end_drawing clear_background show_cursor close_window").split():
            stubs[name] = noop
        stubs.update(VaultifySystem=lambda: self.s, window_should_close=next_frame,
                     get_screen_width=lambda: 1920, get_screen_height=lambda: 974,
                     load_clean_ui_font=main.Font, prepare_character_sprites=dict,
                     get_frame_time=lambda: 10 if len(rendered) in (2,12) else 0.01,
                     generate_captcha_challenge=lambda: ("a","A",["a"]*3+["b"]*6),
                     get_char_pressed=lambda: chars.pop(0) if chars else 0,
                     is_key_pressed=lambda _: False, is_key_pressed_repeat=lambda _: False,
                     get_mouse_wheel_move=lambda: 0, measure_text_ex=lambda *args: main.Vector2(10,10),
                     draw_ui_text=lambda font, text, *args, **kwargs: rendered[-1].append(text))
        with patch.dict(vars(main), stubs):
            main.main(tasks)
        self.assertIn("1 of 12", rendered[13])
        self.assertIn("2 of 12", rendered[15])
        self.assertIn("3 of 12", rendered[17])
        self.assertIn("2 of 12", rendered[19])
        self.assertIn("1 of 12", rendered[21])
