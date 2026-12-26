"""Compare the real Models lab adapters against synthetic HTTP responses."""

from collections import deque
from dataclasses import replace
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from mindgarden.adapters.chatgpt_credentials import ChatGPTStore
from mindgarden.adapters.studio_chatgpt import (
    OPENAI_HOST,
    ChatGPTProvider,
    _ChatGPTEndpoint,
)
from mindgarden.adapters.studio_model_http import (
    GEMINI_HOST,
    GeminiProvider,
    _JsonEndpoint,
)
from mindgarden.application.model_lab import PROMPT, SCENARIO, ModelLab
from mindgarden.domain.validation import ContractError
from tests.test_studio_chatgpt import (
    CATALOG,
    CREDENTIALS,
    MODEL,
    TOKEN,
    completed,
    event,
    text_item,
)
from tests.test_studio_model_http import API_KEY, GEMINI_MODEL, gemini_answer


class StudioProviderConformanceTests(unittest.TestCase):
    def test_switch_preserves_exact_input_and_independent_approval_after_reauth(self):
        answer = "USD 2259.76 [S1]. Coverage is incomplete [S2]. Review -19.99 [S3]."
        sse = event("response.output_text.delta", {"delta": answer}) + completed(
            [text_item(answer)]
        )
        chatgpt_run = "/v1/responses"
        gemini_list = "/v1/models?pageSize=100"
        gemini_run = "/v1/" + GEMINI_MODEL + ":generateContent"
        responses = {
            "/v1/models": deque([(200, "application/json", CATALOG)] * 2),
            chatgpt_run: deque(
                [
                    (200, "text/event-stream", sse),
                    (
                        401,
                        "application/json",
                        {"error": "synthetic upstream diagnostic"},
                    ),
                    (200, "text/event-stream", sse),
                ]
            ),
            gemini_list: deque(
                [
                    (
                        200,
                        "application/json",
                        {
                            "models": [
                                {
                                    "name": GEMINI_MODEL,
                                    "supportedGenerationMethods": ["generateContent"],
                                }
                            ]
                        },
                    )
                ]
            ),
            gemini_run: deque(
                [(200, "application/json", gemini_answer({"text": answer}))]
            ),
        }
        requests = []

        class FixtureHandler(BaseHTTPRequestHandler):
            def reply(self):
                length = int(self.headers.get("Content-Length", "0"))
                requests.append(
                    (
                        self.command,
                        self.path,
                        self.headers.get("Authorization"),
                        self.headers.get("x-goog-api-key"),
                        self.headers.get("Accept"),
                        json.loads(self.rfile.read(length)) if length else None,
                    )
                )
                status, content_type, payload = responses[self.path].popleft()
                raw = (
                    json.dumps(payload).encode()
                    if content_type == "application/json"
                    else payload
                )
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            do_GET = do_POST = reply

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
        worker = Thread(
            target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
        )
        worker.start()
        self.addCleanup(server.server_close)
        self.addCleanup(worker.join, 2)
        self.addCleanup(server.shutdown)
        connections = []

        def connect(host, port, *, timeout):
            connections.append((host, port))
            return HTTPConnection("127.0.0.1", server.server_port, timeout=timeout)

        state = Path(self.enterContext(TemporaryDirectory())).resolve() / "consent"
        store = ChatGPTStore(state)
        store.save(CREDENTIALS)
        lab = ModelLab(
            (
                ChatGPTProvider(
                    state, endpoint=_ChatGPTEndpoint(connect), clock=lambda: 1000
                ),
                GeminiProvider(
                    api_key=API_KEY, endpoint=_JsonEndpoint(GEMINI_HOST, 443, connect)
                ),
            )
        )
        chatgpt = {"provider": "chatgpt", "model": MODEL}
        gemini = {"provider": "gemini", "model": GEMINI_MODEL}
        for selection in (chatgpt, gemini):
            lab.check({"provider": selection["provider"]})

        def approve(selection):
            preview = lab.preview(selection)
            self.assertEqual(preview["prompt"], PROMPT)
            self.assertEqual(preview["scenario"], SCENARIO["id"])
            self.assertEqual(preview["disclosure"], "cloud")
            return {**selection, "preview_sha256": preview["preview_sha256"]}

        approved_chatgpt, approved_gemini = approve(chatgpt), approve(gemini)
        for selection, other in (
            (chatgpt, approved_gemini),
            (gemini, approved_chatgpt),
        ):
            with self.assertRaisesRegex(ContractError, "^MODEL_REVIEW:"):
                lab.run({**selection, "preview_sha256": other["preview_sha256"]})
        self.assertEqual([request[0] for request in requests], ["GET", "GET"])
        self.assertEqual(lab.run(approved_chatgpt), {**chatgpt, "text": answer})

        failed = approve(chatgpt)
        prior_gemini = lab.snapshot()["providers"][1]
        with self.assertRaisesRegex(ContractError, "^MODEL_REAUTH:") as error:
            lab.run(failed)
        self.assertNotIn("synthetic upstream diagnostic", str(error.exception))
        chatgpt_status, gemini_status = lab.snapshot()["providers"]
        self.assertEqual(chatgpt_status["status"], "unconfigured")
        self.assertEqual(chatgpt_status["models"], [])
        self.assertEqual(gemini_status, prior_gemini)
        self.assertEqual(lab.run(approved_gemini), {**gemini, "text": answer})

        renewed_token = "synthetic-renewed-access-token"
        store.save(replace(CREDENTIALS, access_token=renewed_token))
        lab.check({"provider": "chatgpt"})
        with self.assertRaisesRegex(ContractError, "^MODEL_REVIEW:"):
            lab.run(failed)
        self.assertEqual(lab.run(approve(chatgpt)), {**chatgpt, "text": answer})

        chatgpt_payload = {
            "model": MODEL,
            "input": [{"role": "user", "content": PROMPT}],
            "store": False,
            "stream": True,
        }
        gemini_payload = {
            "store": False,
            "contents": [{"role": "user", "parts": [{"text": PROMPT}]}],
            "generationConfig": {
                "candidateCount": 1,
                "maxOutputTokens": 1024,
                "responseModalities": ["TEXT"],
            },
        }
        self.assertEqual(
            requests,
            [
                (
                    "GET",
                    "/v1/models",
                    "Bearer " + TOKEN,
                    None,
                    "application/json",
                    None,
                ),
                ("GET", gemini_list, None, API_KEY, "application/json", None),
                (
                    "POST",
                    chatgpt_run,
                    "Bearer " + TOKEN,
                    None,
                    "text/event-stream",
                    chatgpt_payload,
                ),
                (
                    "POST",
                    chatgpt_run,
                    "Bearer " + TOKEN,
                    None,
                    "text/event-stream",
                    chatgpt_payload,
                ),
                ("POST", gemini_run, None, API_KEY, "application/json", gemini_payload),
                (
                    "GET",
                    "/v1/models",
                    "Bearer " + renewed_token,
                    None,
                    "application/json",
                    None,
                ),
                (
                    "POST",
                    chatgpt_run,
                    "Bearer " + renewed_token,
                    None,
                    "text/event-stream",
                    chatgpt_payload,
                ),
            ],
        )
        self.assertEqual(
            connections,
            [
                (OPENAI_HOST, 443),
                (GEMINI_HOST, 443),
                (OPENAI_HOST, 443),
                (OPENAI_HOST, 443),
                (GEMINI_HOST, 443),
                (OPENAI_HOST, 443),
                (OPENAI_HOST, 443),
            ],
        )
        for secret in (
            API_KEY,
            TOKEN,
            renewed_token,
            CREDENTIALS.refresh_token,
            CREDENTIALS.id_token,
        ):
            self.assertNotIn(secret, repr(lab.snapshot()))
