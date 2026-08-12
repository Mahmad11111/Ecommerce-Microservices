import pika
import json
import time

def callback(ch, method, properties, body):
    # This function is triggered whenever a new message arrives in the queue
    order_data = json.loads(body.decode())
    print(f" [x] Received order: {order_data}")
    
    # Simulate processing time (e.g., saving to database, validating payment)
    time.sleep(2)
    print(f" [x] Successfully processed order ID: {order_data['order_id']}")
    
    # Acknowledge to RabbitMQ that the message has been processed and can be removed
    ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    # Connect to local RabbitMQ broker
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()

    # Ensure the queue exists
    channel.queue_declare(queue='order_queue', durable=True)

    # Fair dispatch: Don't give more than one message to a worker at a time
    channel.basic_qos(prefetch_count=1)

    # Tell RabbitMQ to call the callback function when a message arrives
    channel.basic_consume(queue='order_queue', on_message_callback=callback)

    print(' [*] Waiting for orders. To exit press CTRL+C')
    channel.start_consuming()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Interrupted')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)