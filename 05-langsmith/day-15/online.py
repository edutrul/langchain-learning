"""Produce responses first, then drain independent quality evaluation jobs."""
import asyncio
from dataclasses import replace
import json
from support_app.config import Settings
from support_app.evaluation.online import OnlineEvaluator, serve
from support_app.observability.monitoring import summarize
from support_app.observability.alerts import alerts

async def main():
    settings = Settings()
    requests = [
        ({"question": "Export Alpha", "product": "alpha"}, settings),
        ({"question": "Export Beta", "product": "beta"}, settings),
        ({"question": "What is the price?", "product": "alpha"}, settings),
        ({"question": "Export Beta", "product": "beta"}, replace(settings, regressed=True)),
        ({"product": "alpha"}, settings),  # Controlled operational input failure.
    ]
    async with OnlineEvaluator() as monitor:
        for inputs, configuration in requests:
            try:
                response = await serve(inputs, configuration, monitor)
                print("Delivered:", response["answer"])
            except KeyError:
                print("Operational error: missing question")
        print("Responses delivered; draining remaining evaluation jobs.")
    metrics = summarize(monitor.events)
    print("Metrics:", json.dumps(metrics, sort_keys=True))
    print("Alerts:", alerts(metrics))

if __name__ == "__main__":
    asyncio.run(main())
