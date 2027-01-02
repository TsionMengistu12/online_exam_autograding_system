import json
import logging
import time

import pika

from django.conf import settings
from django.core.management.base import BaseCommand
from reports.events import process_result_generated

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Consume result events and update reporting aggregates."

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
                        settings.RABBITMQ_USER,
                        settings.RABBITMQ_PASSWORD,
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
                channel.queue_declare(
                    queue=settings.RABBITMQ_REPORTING_QUEUE,
                    durable=True,
                )
                channel.queue_bind(
                    exchange=settings.RABBITMQ_EXCHANGE,
                    queue=settings.RABBITMQ_REPORTING_QUEUE,
                    routing_key="result.generated",
                )
                channel.basic_qos(prefetch_count=1)

                def process_message(ch, method, properties, body):
                    try:
                        event = json.loads(body.decode("utf-8"))
                        process_result_generated(event)
                    except (ValueError, KeyError, TypeError):
                        logger.exception("Rejecting invalid reporting event")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                    except Exception:
                        logger.exception("Reporting event processing failed")
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
                    else:
                        ch.basic_ack(delivery_tag=method.delivery_tag)

                channel.basic_consume(
                    queue=settings.RABBITMQ_REPORTING_QUEUE,
                    on_message_callback=process_message,
                )
                self.stdout.write(
                    self.style.SUCCESS("Reporting event consumer is running.")
                )
                channel.start_consuming()
            except KeyboardInterrupt:
                if connection and connection.is_open:
                    connection.close()
                return
            except Exception:
                logger.exception(
                    "Reporting consumer connection failed. Retrying shortly."
                )
                if connection and connection.is_open:
                    connection.close()
                time.sleep(5)
