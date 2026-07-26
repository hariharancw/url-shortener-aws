# Updated via CI/CD pipeline
# Updated via CI/CD pipeline
import json, boto3, string, random, os

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def generate_short_code():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=6))

def lambda_handler(event, context):
    http_method = event.get('httpMethod') or \
        event.get('requestContext', {}).get('http', {}).get('method')
    path = event.get('path') or event.get('rawPath', '/')

    if http_method == 'POST':  # Create short URL
        body = json.loads(event.get('body', '{}'))
        original_url = body.get('url')
        short_code = generate_short_code()
        table.put_item(Item={'short_code': short_code, 'original_url': original_url})
        return {'statusCode': 200, 'headers': cors_headers(),
                'body': json.dumps({'short_code': short_code})}

    if http_method == 'GET' and path != '/':  # Redirect
        short_code = path.strip('/')
        response = table.get_item(Key={'short_code': short_code})
        item = response.get('Item')
        if not item:
            return {'statusCode': 404, 'body': json.dumps({'error': 'Not found'})}
        return {'statusCode': 301, 'headers': {'Location': item['original_url']}, 'body': ''}

def cors_headers():
    return {'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'}
