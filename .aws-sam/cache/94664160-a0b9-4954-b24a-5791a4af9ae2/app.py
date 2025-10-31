import json
import boto3

# from aws_xray_sdk.core import xray_recorder
# from aws_xray_sdk.core import patch_all

# patch_all()

client = boto3.client(service_name='bedrock-runtime')
#modelId = "anthropic.claude-3-haiku-20240307-v1:0"
# クロスリージョン推論
#modelId = "us.anthropic.claude-3-haiku-20240307-v1:0"
modelId = os.environ["MODEL_ID"]

accept = "application/json"
contentType = "application/json"

def lambda_handler(event, context):
    print(event['body'])
    body = json.loads(event['body'])

    input_text = body['input_text']
    history = body['history']
    system_msg = """
    あなたは優秀なアシスタントです。
    <これまでの会話>タグで示された会話履歴を参考にしつつ、
    <ユーザーのコメント>タグの内容に対して適切な回答を提示して下さい。
    なお、あなたの回答にはユーザーのコメントやこれまでの会話内容を含めず、あなたの回答のみ提示して下さい。
    """
    
    prompt = f'{system_msg} <ユーザーのコメント> {input_text}</ユーザーのコメント> <これまでの会話>{history}</これまでの会話>'

    # Format the request payload using the model's native structure.
    native_request = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 200000,
        "temperature": 0.5,
        "messages": [
            {
                "role": "user",
                "content": [{"type": "text", "text": prompt}],
            }
        ],
    }

    try:
        body = json.dumps(native_request)

        response = client.invoke_model(
            body=body, modelId=modelId, accept=accept, contentType=contentType
        )

        
        # Decode the response body.
        model_response = json.loads(response["body"].read())
        
        # Extract and print the response text.
        response_text = model_response["content"][0]["text"]
        print(response_text)


    except Exception as e:
        print("--- Exception")
        print(e)


    return {
        'statusCode': 200,
        'body': json.dumps({
            'output_text': response_text
        }),
        'isBase64Encoded': False,
        'headers': {
            'Access-Control-Allow-Origin': '*',
            'content-type': 'application/json;charset=UTF-8'
        }
    }