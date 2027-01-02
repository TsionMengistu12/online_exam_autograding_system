import json
import logging
import time
import uuid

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
                if settings.RABBITMQ_URL:
                    parameters = pika.URLParameters(settings.RABBITMQ_URL)
                    parameters.heartbeat = 600
                    parameters.blocked_connection_timeout = 300
                else:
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
                    routing_key="result.generated",
                )

                channel.queue_bind(
                    exchange=settings.RABBITMQ_EXCHANGE,
                    queue=settings.RABBITMQ_QUEUE,
                    routing_key="exam.published",
                )
                channel.queue_bind(
                    exchange=settings.RABBITMQ_EXCHANGE,
                    queue=settings.RABBITMQ_QUEUE,
                    routing_key="exam.cancelled",
                )

                channel.basic_qos(prefetch_count=1)

                def process_event(ch, method, properties, body):
                    try:
                        event = json.loads(body.decode("utf-8"))
                        event_id = uuid.UUID(event["event_id"])
                        event_type = event["event_type"]
                        data = event["data"]

                        if event_type in ["EXAM_PUBLISHED", "EXAM_CANCELLED"]:
                            recipients = data.get("assigned_student_ids", [])
                            if event_type == "EXAM_PUBLISHED":
                                title = "Exam published"
                                message = f"{data['title']} is available."
                                notification_type = "EXAM_PUBLISHED"
                            else:
                                title = "Exam cancelled"
                                message = f"{data['title']} has been cancelled."
                                notification_type = "EXAM_CANCELLED"
                            related_object_id = data["exam_id"]
                        elif event_type == "RESULT_GENERATED":
                            recipients = [data["student_id"]]
                            title = "Exam result available"
                            message = (
                                f"Your exam result is available. You scored "
                                f"{data['percentage']}% and "
                                f"{'passed' if data['passed'] else 'did not pass'}."
                            )
                            notification_type = "EXAM_GRADED"
                            related_object_id = data["exam_id"]
                        else:
                            raise ValueError(f"Unsupported event type: {event_type}")

                        close_old_connections()
                        for recipient_id in recipients:
                            Notification.objects.get_or_create(
                                event_id=event_id,
                                recipient_id=recipient_id,
                                defaults={
                                    "title": title,
                                    "message": message,
                                    "notification_type": notification_type,
                                    "related_object_id": related_object_id,
                                },
                            )

                        ch.basic_ack(delivery_tag=method.delivery_tag)

                        self.stdout.write(
                            self.style.SUCCESS(
                                f"Notification event processed: {event_type}"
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
