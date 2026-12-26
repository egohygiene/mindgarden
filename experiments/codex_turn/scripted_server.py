"""Fictional App Server transcripts used only by the offline rehearsal."""

import json
import sys
from time import sleep


THREAD = "fictional-thread"
TURN = "fictional-turn"
ITEM = "fictional-answer"


def read(method, identifier=None):
    frame = json.loads(sys.stdin.readline())
    assert frame["method"] == method and frame.get("id") == identifier
    return frame["params"]


def send(frame):
    print(json.dumps(frame, ensure_ascii=False, separators=(",", ":")), flush=True)


def result(identifier, value):
    send({"id": identifier, "result": value})


def notify(method, **params):
    send({"method": method, "params": params})


def delta(text, *, thread=THREAD):
    notify(
        "item/agentMessage/delta", threadId=thread, turnId=TURN, itemId=ITEM, delta=text
    )


def complete(status):
    notify(
        "turn/completed",
        threadId=THREAD,
        turn={"id": TURN, "status": status, "items": []},
    )


def scripted_turn(mode):
    read("initialize", 1)
    result(1, {"userAgent": "fictional-stdio-fixture"})
    read("initialized")
    params = read("thread/start", 2)
    assert params["sandbox"] == "read-only" and params["approvalPolicy"] == "never"
    assert params["ephemeral"] is True
    result(
        2,
        {
            "cwd": params["cwd"],
            "approvalPolicy": "never",
            "sandbox": {"type": "readOnly", "networkAccess": False},
            "thread": {
                "id": THREAD,
                "path": None,
                "ephemeral": mode != "persistent-thread",
            },
        },
    )
    if mode == "persistent-thread":
        return
    if mode == "pre-dispatch-cancel":
        assert sys.stdin.readline() == ""
        return
    params = read("turn/start", 3)
    assert params["threadId"] == THREAD and params["approvalPolicy"] == "never"
    assert params["sandboxPolicy"] == {"type": "readOnly", "networkAccess": False}
    [item] = params["input"]
    assert item["type"] == "text"
    disclosure = json.loads(item["text"])
    assert set(disclosure) == {"question", "reviewed_notes"}
    assert disclosure["question"] == "What accessibility experiment is proposed?"
    [note] = disclosure["reviewed_notes"]
    assert set(note) == {"title", "content", "caveats", "uncertainty"}
    assert "keyboard-navigation" in note["content"]
    assert "private-never-send" not in item["text"]
    if mode == "tool-request":
        send(
            {"id": "fictional-server-request", "method": "item/tool/call", "params": {}}
        )
        assert sys.stdin.readline() == ""
        return
    if mode == "pre-response-delta":
        delta("Reviewed fixture ")
    result(3, {"turn": {"id": TURN, "status": "inProgress", "items": []}})
    if mode == "disconnect":
        return
    if mode == "timeout":
        sleep(5)
        return
    if mode == "malformed":
        print("not valid JSON", flush=True)
        return
    if mode == "wrong-thread":
        delta("Fictional wrong-thread data", thread="unrelated-thread")
        return
    if mode == "unsupported-item":
        notify(
            "item/started",
            threadId=THREAD,
            turnId=TURN,
            item={"type": "commandExecution"},
        )
        return
    if mode == "output-budget":
        delta("x" * 12_289)
        return
    if mode == "wire-budget":
        delta("x" * 65_537)
        return
    if mode != "pre-response-delta":
        delta("Reviewed fixture ")
    if mode == "interrupt":
        assert read("turn/interrupt", 4) == {"threadId": THREAD, "turnId": TURN}
        delta("Suppressed after interrupt")
        complete("interrupted")
        result(4, {})
    elif mode == "revoked":
        assert sys.stdin.readline() == ""
    else:
        delta("answer.")
        complete("completed")


if __name__ == "__main__":
    scripted_turn(sys.argv[1])
