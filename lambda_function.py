import boto3
import json
import os
import resend
from system_prompt import get_system_prompt, get_first_email_user_prompt
from model_inference import run_model
from email_renderer import render_email_html


def get_secret_keys():
    client = boto3.client("secretsmanager")
    response = client.get_secret_value(SecretId="prod/resend")
    return json.loads(response["SecretString"])


def lambda_handler(event, context):
    secrets = get_secret_keys()

    resend.api_key = secrets["RESEND_API_KEY"]
    os.environ["OPENAI_API_KEY"] = secrets["OPENAI_API_KEY"]

    name = event["name"]

    output = run_model(get_system_prompt(), get_first_email_user_prompt(name))
    html_body = render_email_html(output.body_text)

    params = {
        "from": "AgentMank <noreply@projectmayank.online>",
        "to": [event["to"]],
        "subject": output.subject,
        "html": html_body,
    }

    email = resend.Emails.send(params)
    return {"statusCode": 200, "body": json.dumps(email)}