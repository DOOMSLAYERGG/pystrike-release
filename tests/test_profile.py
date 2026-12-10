import os
import sys
import unittest
from pathlib import Path
from unittest.mock import call, mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from user_profile.player_profile import LEGACY_PROFILE_PATH, PROFILE_DIR, PROFILE_PATH, Profile


class ProfileTests(unittest.TestCase):
    def test_profile_and_stats_persist(self):
        path = "profile.json"
        with patch("builtins.open", side_effect=FileNotFoundError):
            profile = Profile(path)
        self.assertTrue(profile.set_nickname("  игрок  "))
        profile.avatar_path = "avatar.png"
        profile.record_kill("AK-47")
        profile.record_kill("AK-47")
        profile.record_kill("M4A4")
        profile.record_death()
        profile.record_round(True)
        profile.record_round(False)

        output = mock_open()
        nickname_output = mock_open()

        def open_profile_file(file_path, *args, **kwargs):
            return nickname_output() if file_path == profile.nickname_path else output()

        with patch("builtins.open", side_effect=open_profile_file), patch("user_profile.player_profile.os.makedirs"):
            self.assertTrue(profile.save())
        serialized = "".join(write_call.args[0] for write_call in output().write.call_args_list)
        with patch("builtins.open", mock_open(read_data=serialized)):
            loaded = Profile(path)
        self.assertEqual(loaded.nickname, "игрок")
        self.assertEqual(loaded.avatar_path, "avatar.png")
        self.assertEqual((loaded.rounds, loaded.rounds_won), (2, 1))
        self.assertEqual((loaded.kills, loaded.deaths), (3, 1))
        self.assertEqual(loaded.favorite_weapon, "AK-47")

    def test_empty_nickname_and_empty_favorite(self):
        with patch("builtins.open", side_effect=FileNotFoundError):
            profile = Profile("profile.json")
        self.assertFalse(profile.set_nickname("   "))
        self.assertEqual(profile.favorite_weapon, "Нет данных")

    def test_default_profile_loads_legacy_file(self):
        legacy = mock_open(read_data='{"nickname": "Старый ник", "kills": 4}')
        with patch("builtins.open", side_effect=[FileNotFoundError, legacy()]) as open_file:
            profile = Profile()
        self.assertEqual(profile.path, PROFILE_PATH)
        self.assertEqual(profile.nickname, "Старый ник")
        self.assertEqual(profile.kills, 4)
        self.assertEqual(open_file.call_args_list[1].args[0], LEGACY_PROFILE_PATH)

    def test_save_creates_user_data_directory(self):
        with patch("builtins.open", side_effect=FileNotFoundError):
            profile = Profile("user-data/profile.json")
        with patch("builtins.open", mock_open()), patch("user_profile.player_profile.os.makedirs") as makedirs:
            self.assertTrue(profile.save())
        self.assertEqual(
            [call.args for call in makedirs.call_args_list],
            [("user-data",), (os.path.join(os.path.abspath("user-data"), "profile"),)],
        )
        self.assertTrue(all(call.kwargs == {"exist_ok": True} for call in makedirs.call_args_list))

    def test_save_writes_nickname_text_file(self):
        profile = Profile(os.path.join("user-data", "profile.json"))
        self.assertTrue(profile.set_nickname("Точный ник"))
        output = mock_open()
        with patch("builtins.open", output), patch("user_profile.player_profile.os.makedirs"):
            self.assertTrue(profile.save())
        self.assertIn(call(profile.nickname_path, "w", encoding="utf-8"), output.call_args_list)
        self.assertEqual(output().write.call_args_list[-1].args[0], "Точный ник")

    def test_avatar_is_copied_and_previous_saved_avatar_is_removed(self):
        profile = Profile(os.path.join("user-data", "profile.json"))
        source = "upload.png"
        replacement = "replacement.jpg"
        with patch("user_profile.player_profile.shutil.copy2") as copy_file, \
                patch("user_profile.player_profile.os.replace") as replace_file, \
                patch("user_profile.player_profile.os.remove") as remove_file, \
                patch("user_profile.player_profile.os.makedirs"):
            self.assertTrue(profile.save_avatar(source))
            first_saved_avatar = profile.avatar_path
            self.assertNotEqual(first_saved_avatar, source)
            self.assertTrue(profile.save_avatar(replacement))

        self.assertEqual(copy_file.call_args_list, [
            call(source, os.path.join(profile.profile_dir, "avatar.png.tmp")),
            call(replacement, os.path.join(profile.profile_dir, "avatar.jpg.tmp")),
        ])
        self.assertEqual(replace_file.call_args_list, [
            call(os.path.join(profile.profile_dir, "avatar.png.tmp"),
                 os.path.join(profile.profile_dir, "avatar.png")),
            call(os.path.join(profile.profile_dir, "avatar.jpg.tmp"),
                 os.path.join(profile.profile_dir, "avatar.jpg")),
        ])
        remove_file.assert_called_once_with(first_saved_avatar)
        self.assertEqual(profile.avatar_path, os.path.join(profile.profile_dir, "avatar.jpg"))

    def test_avatar_replacement_keeps_same_path_with_different_case(self):
        profile = Profile(os.path.join("user-data", "profile.json"))
        profile.avatar_path = os.path.join(profile.profile_dir, "AVATAR.PNG")
        with patch("user_profile.player_profile.shutil.copy2"), \
                patch("user_profile.player_profile.os.replace"), \
                patch("user_profile.player_profile.os.remove") as remove_file, \
                patch("user_profile.player_profile.os.makedirs"):
            self.assertTrue(profile.save_avatar("new-upload.png"))
        remove_file.assert_not_called()

    def test_default_profile_directory_is_under_user_data(self):
        self.assertEqual(PROFILE_DIR, os.path.join(os.path.dirname(PROFILE_PATH), "profile"))


if __name__ == "__main__":
    unittest.main()
