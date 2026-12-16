"""Exercise real Git against temporary local storage. No external service calls."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sync_public as target


class Restore(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.remote = root / "remote.git"
        self.bundle = root / "fixture.bundle"
        self.src = root / "source"
        self.git = target.run
        self.git("git", "init", "--bare", str(self.remote))
        self.git("git", "init", "-b", "main", str(self.src))
        self.base = self.commit("first")
        self.tip = self.commit("second")
        self.git("git", "bundle", "create", str(self.bundle), "main", cwd=self.src)
        self.enterContext(patch.object(target, "BASE", self.base))
        self.enterContext(patch.object(target, "URL", str(self.remote)))
        self.info = dict(full_name=target.REPO, private=False, visibility="public",
                         archived=False, fork=False, permissions=dict(push=True),id=42)
        self.pushes = self.creates = 0
        self.enterContext(patch.object(target, "run", self.fake))

    def commit(self, message):
        self.git("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "--allow-empty", "-m", message, cwd=self.src)
        return self.git("git", "rev-parse", "HEAD", cwd=self.src)

    def fake(self, *args, cwd=None):
        if args[0] == "gh":
            if "user" in args:
                return target.OWNER
            if "POST" in args:
                self.assertIn("private=false", args)
                self.assertIn("user/repos", args)
                self.creates += 1
                return ""
            return json.dumps(self.info)
        if "push" in args:
            self.pushes += 1
        return self.git(*args, cwd=cwd)

    def test_sync_once(self):
        self.assertEqual(target.sync(self.bundle, create=True), self.tip)
        self.assertEqual(target.sync(self.bundle), self.tip)
        self.assertEqual((self.creates, self.pushes), (1,1))
        self.git("git","merge-base","--is-ancestor",self.base,"main",cwd=self.remote)

    def test_conflict(self):
        other = self.commit("existing")
        self.git("git", "push", str(self.remote), "main", cwd=self.src)
        with self.assertRaises(ValueError):
            target.sync(self.bundle)
        self.assertEqual(self.pushes, 0)
        self.assertEqual(self.git("git","rev-parse","main",cwd=self.remote),other)

    def test_refuse_destination(self):
        for key, value in (("private",True),("visibility","private"),("fork",True),
                           ("full_name","other/repo"),("permissions",{})):
            with patch.dict(self.info, {key:value}), self.assertRaises(ValueError):
                target.sync(self.bundle)
        self.assertEqual(self.pushes,0)

    def test_resume_prior_checkpoint(self):
        self.git("git","push",str(self.remote),self.base+":refs/heads/main",cwd=self.src)
        self.git("git","push",str(self.remote),self.base+":refs/heads/notes",cwd=self.src)
        self.assertEqual(target.sync(self.bundle),self.tip)
        self.assertEqual(target.sync(self.bundle),self.tip)
        self.assertEqual(self.pushes,1)
        self.assertEqual(self.git("git","rev-parse","notes",cwd=self.remote),self.base)

    def test_no_main_with_other_work(self):
        self.git("git","push",str(self.remote),self.base+":refs/heads/notes",cwd=self.src)
        with self.assertRaises(ValueError):
            target.sync(self.bundle)
        self.assertEqual(self.pushes,0)

    def test_refuse_push_only_rewrite(self):
        import os
        other = self.remote.with_name("other.git")
        self.git("git","init","--bare",str(other))
        with patch.dict(os.environ, {"GIT_CONFIG_COUNT":"1",
                        "GIT_CONFIG_KEY_0":"url."+str(other)+".pushInsteadOf",
                        "GIT_CONFIG_VALUE_0":str(self.remote)}):
            with self.assertRaises(ValueError):
                target.sync(self.bundle)
        self.assertEqual(self.git("git","ls-remote",str(other)),"")
        self.assertEqual(self.pushes,0)

    def test_concurrent_update_stops_before_push(self):
        def change_remote(*args,cwd=None):
            result = self.fake(*args,cwd=cwd)
            if "ls-remote" in args and not result:
                self.git("git","push",str(self.remote),self.base+":refs/heads/main",cwd=self.src)
            return result
        with patch.object(target,"run",change_remote), self.assertRaisesRegex(ValueError,"changed"):
            target.sync(self.bundle)
        self.assertEqual(self.pushes,0)
        self.assertEqual(self.git("git","rev-parse","main",cwd=self.remote),self.base)
