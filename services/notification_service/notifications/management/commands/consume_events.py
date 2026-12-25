import json
import logging
import time

import pika

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import close_old_connections

from notifications.models import Notification

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Listen for application events and create notifications."

    def handle(self, *args, **options):

        while True:
            connection = None

            try:
                credentials = pika.PlainCredentials(
                    settings.RABBITMQ_USER, settings.RABBITMQ_PASSWORD
                )

                parameters = pika.ConnectionParameters(
                    host=settings.RABBITMQ_HOST,
                    credentials=credentials,
                    heartbeat=600,
                    blocked_connection_timeout=300,
                )

                connection = pika.BlockingConnection(parameters)
                channel = connection.channel()

                channel.exchange_declare(
                    exchange=settings.RABBITMQ_EXCHANGE,
                    exchange_type="topic",
                    durable=True,
                )

                channel.queue_declare(queue=settings.RABBITMQ_QUEUE, durable=True)

                channel.queue_bind(
                    exchange=settings.RABBITMQ_EXCHANGE,
                    queue=settings.RABBITMQ_QUEUE,
                    routing_key="result.graded",
                )

                channel.queue_bind(
                    exchange=settings.RABBITMQ_EXCHANGE,
                    queue=settings.RABBITMQ_QUEUE,
                    routing_key="exam.published",
                )

                channel.basic_qos(prefetch_count=1)

                def process_event(ch, method, properties, body):
                    try:
                        event = json.loads(body.decode("utf-8"))

                        required_fields = [
                            "recipient_id",
                            "title",
                            "message",
                            "notification_type",
                        ]

                        for field in required_fields:
                            if not event.get(field):
                                raise ValueError(f"Missing required field: {field}")

                        close_old_connections()

                        Notification.objects.create(
                            recipient_id=event["recipient_id"],
                            title=event["title"],
                            message=event["message"],
                            notification_type=event["notification_type"],
                            related_object_id=event.get("related_object_id"),
                        )

                        ch.basic_ack(delivery_tag=method.delivery_tag)

                        self.stdout.write(
                            self.style.SUCCESS(
                                f"Notification created: {event['title']}"
                            )
                        )

                    except Exception as error:
                        logger.exception(
                            "Failed to process notification event: %s", error
                        )

                        # Reject invalid messages rather than retrying forever.
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

                channel.basic_consume(
                    queue=settings.RABBITMQ_QUEUE, on_message_callback=process_event
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        "Notification worker is listening for RabbitMQ events..."
                    )
                )

                channel.start_consuming()

            except KeyboardInterrupt:
                if connection and connection.is_open:
                    connection.close()
                self.stdout.write("Notification worker stopped.")
                break

            except Exception as error:
                self.stderr.write(
                    self.style.ERROR(
                        f"RabbitMQ connection failed: {error}. Retrying in 5 seconds..."
                    )
                )

                if connection and connection.is_open:
                    connection.close()

                time.sleep(5)
