import pika
import json

# Connect to RabbitMQ running locally
connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
channel = connection.channel()

# Declare a durable queue to bypass deprecated feature flags
channel.queue_declare(queue='order_queue', durable=True)

# Sample order payload
order_data = {
    "order_id": 101,
    "item": "Mechanical Keyboard",
    "price": 75.00,
    "status": "CREATED"
}

# Publish the message to the queue
channel.basic_publish(
    exchange='',
    routing_key='order_queue',
    body=json.dumps(order_data),
    properties=pika.BasicProperties(
        delivery_mode=2,  # Make message persistent
    )
)

print(f" [x] Sent order event: {order_data}")
connection.close()