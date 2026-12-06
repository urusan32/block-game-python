import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def before_scenario(context, scenario):
    context.tmpdir = tempfile.mkdtemp(prefix="blockgame-test-")
    context.scores_path = os.path.join(context.tmpdir, "scores.txt")
    context.piece_order = None
    context.app = None
    context.sounds = []


def after_scenario(context, scenario):
    shutil.rmtree(context.tmpdir, ignore_errors=True)
