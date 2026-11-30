import serverless_wsgi

import config
from app import app


def lambda_handler(event, context):
    """AWS Lambda entry point: bridges API Gateway and Flask."""
    for prefix in config.API_PATH_PREFIXES:
        if prefix and event["path"].startswith(prefix):
            event["path"] = event["path"][len(prefix):]
            break

    if not event["path"].startswith("/"):
        event["path"] = "/" + event["path"]

    return serverless_wsgi.handle_request(app, event, context)
