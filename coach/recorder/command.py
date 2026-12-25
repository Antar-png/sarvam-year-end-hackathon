from ..shared.ledger import DEFAULT_PATH
from .server import PORT, make_server


def record(parser, words):
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args(words)
    server = make_server(DEFAULT_PATH, args.port)
    print(f"Recording. Use this address in your app instead of https://api.sarvam.ai:\n"
          f"  http://127.0.0.1:{args.port}/YOUR-APP-NAME\nPress Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
