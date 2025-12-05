"""
HTTP Status Code Constants

This module provides constants for HTTP status codes used throughout the
performance testing framework. Using named constants improves code readability
and maintainability.

Usage:
    from src.utils.http_status_codes import HTTPStatus

    if response.status_code == HTTPStatus.OK:
        # Handle successful response
        pass
    elif response.status_code == HTTPStatus.UNAUTHORIZED:
        # Handle authentication error
        pass
"""

from enum import IntEnum


class HTTPStatus(IntEnum):
    """
    HTTP status codes as defined in RFC 2616, RFC 6585, and RFC 7538.

    This enum provides named constants for all standard HTTP status codes,
    making the code more readable and less error-prone than using magic numbers.
    """

    # 1xx Informational
    CONTINUE = 100
    SWITCHING_PROTOCOLS = 101
    PROCESSING = 102
    EARLY_HINTS = 103

    # 2xx Success
    OK = 200
    CREATED = 201
    ACCEPTED = 202
    NON_AUTHORITATIVE_INFORMATION = 203
    NO_CONTENT = 204
    RESET_CONTENT = 205
    PARTIAL_CONTENT = 206
    MULTI_STATUS = 207
    ALREADY_REPORTED = 208
    IM_USED = 226

    # 3xx Redirection
    MULTIPLE_CHOICES = 300
    MOVED_PERMANENTLY = 301
    FOUND = 302
    SEE_OTHER = 303
    NOT_MODIFIED = 304
    USE_PROXY = 305
    TEMPORARY_REDIRECT = 307
    PERMANENT_REDIRECT = 308

    # 4xx Client Error
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    PAYMENT_REQUIRED = 402
    FORBIDDEN = 403
    NOT_FOUND = 404
    METHOD_NOT_ALLOWED = 405
    NOT_ACCEPTABLE = 406
    PROXY_AUTHENTICATION_REQUIRED = 407
    REQUEST_TIMEOUT = 408
    CONFLICT = 409
    GONE = 410
    LENGTH_REQUIRED = 411
    PRECONDITION_FAILED = 412
    PAYLOAD_TOO_LARGE = 413
    URI_TOO_LONG = 414
    UNSUPPORTED_MEDIA_TYPE = 415
    RANGE_NOT_SATISFIABLE = 416
    EXPECTATION_FAILED = 417
    IM_A_TEAPOT = 418
    MISDIRECTED_REQUEST = 421
    UNPROCESSABLE_ENTITY = 422
    LOCKED = 423
    FAILED_DEPENDENCY = 424
    TOO_EARLY = 425
    UPGRADE_REQUIRED = 426
    PRECONDITION_REQUIRED = 428
    TOO_MANY_REQUESTS = 429
    REQUEST_HEADER_FIELDS_TOO_LARGE = 431
    UNAVAILABLE_FOR_LEGAL_REASONS = 451

    # 5xx Server Error
    INTERNAL_SERVER_ERROR = 500
    NOT_IMPLEMENTED = 501
    BAD_GATEWAY = 502
    SERVICE_UNAVAILABLE = 503
    GATEWAY_TIMEOUT = 504
    HTTP_VERSION_NOT_SUPPORTED = 505
    VARIANT_ALSO_NEGOTIATES = 506
    INSUFFICIENT_STORAGE = 507
    LOOP_DETECTED = 508
    NOT_EXTENDED = 510
    NETWORK_AUTHENTICATION_REQUIRED = 511


# Commonly used status code groups for performance testing
class StatusCodeGroups:
    """Grouped status codes for common use cases in performance testing."""

    # Success status codes (2xx)
    SUCCESS = frozenset(
        [
            HTTPStatus.OK,
            HTTPStatus.CREATED,
            HTTPStatus.ACCEPTED,
            HTTPStatus.NO_CONTENT,
            HTTPStatus.PARTIAL_CONTENT,
        ]
    )

    # Client error status codes (4xx)
    CLIENT_ERROR = frozenset(
        [
            HTTPStatus.BAD_REQUEST,
            HTTPStatus.UNAUTHORIZED,
            HTTPStatus.FORBIDDEN,
            HTTPStatus.NOT_FOUND,
            HTTPStatus.METHOD_NOT_ALLOWED,
            HTTPStatus.NOT_ACCEPTABLE,
            HTTPStatus.REQUEST_TIMEOUT,
            HTTPStatus.CONFLICT,
            HTTPStatus.GONE,
            HTTPStatus.UNPROCESSABLE_ENTITY,
            HTTPStatus.TOO_MANY_REQUESTS,
        ]
    )

    # Server error status codes (5xx)
    SERVER_ERROR = frozenset(
        [
            HTTPStatus.INTERNAL_SERVER_ERROR,
            HTTPStatus.NOT_IMPLEMENTED,
            HTTPStatus.BAD_GATEWAY,
            HTTPStatus.SERVICE_UNAVAILABLE,
            HTTPStatus.GATEWAY_TIMEOUT,
        ]
    )

    # Redirection status codes (3xx)
    REDIRECTION = frozenset(
        [
            HTTPStatus.MOVED_PERMANENTLY,
            HTTPStatus.FOUND,
            HTTPStatus.SEE_OTHER,
            HTTPStatus.NOT_MODIFIED,
            HTTPStatus.TEMPORARY_REDIRECT,
            HTTPStatus.PERMANENT_REDIRECT,
        ]
    )

    # Authentication/Authorization related errors
    AUTH_ERROR = frozenset(
        [
            HTTPStatus.UNAUTHORIZED,
            HTTPStatus.FORBIDDEN,
            HTTPStatus.PROXY_AUTHENTICATION_REQUIRED,
        ]
    )

    # Rate limiting and throttling
    RATE_LIMIT = frozenset(
        [
            HTTPStatus.TOO_MANY_REQUESTS,
            HTTPStatus.SERVICE_UNAVAILABLE,
        ]
    )


# Performance testing specific constants
class PerformanceTestingConstants:
    """Constants specifically for performance testing scenarios."""

    # Status codes that should be retried in performance tests
    RETRYABLE_STATUS_CODES = frozenset(
        [
            HTTPStatus.REQUEST_TIMEOUT,
            HTTPStatus.TOO_MANY_REQUESTS,
            HTTPStatus.INTERNAL_SERVER_ERROR,
            HTTPStatus.BAD_GATEWAY,
            HTTPStatus.SERVICE_UNAVAILABLE,
            HTTPStatus.GATEWAY_TIMEOUT,
        ]
    )

    # Status codes that indicate successful API responses for GET requests
    GET_SUCCESS_CODES = frozenset(
        [
            HTTPStatus.OK,
            HTTPStatus.NOT_MODIFIED,
            HTTPStatus.PARTIAL_CONTENT,
        ]
    )

    # Status codes that indicate successful API responses for POST requests
    POST_SUCCESS_CODES = frozenset(
        [
            HTTPStatus.OK,
            HTTPStatus.CREATED,
            HTTPStatus.ACCEPTED,
        ]
    )

    # Status codes that indicate successful API responses for PUT requests
    PUT_SUCCESS_CODES = frozenset(
        [
            HTTPStatus.OK,
            HTTPStatus.CREATED,
            HTTPStatus.ACCEPTED,
            HTTPStatus.NO_CONTENT,
        ]
    )

    # Status codes that indicate successful API responses for DELETE requests
    DELETE_SUCCESS_CODES = frozenset(
        [
            HTTPStatus.OK,
            HTTPStatus.ACCEPTED,
            HTTPStatus.NO_CONTENT,
        ]
    )


def is_success(status_code: int) -> bool:
    """Check if a status code indicates success (2xx)."""
    return status_code in StatusCodeGroups.SUCCESS


def is_client_error(status_code: int) -> bool:
    """Check if a status code indicates client error (4xx)."""
    return status_code in StatusCodeGroups.CLIENT_ERROR


def is_server_error(status_code: int) -> bool:
    """Check if a status code indicates server error (5xx)."""
    return status_code in StatusCodeGroups.SERVER_ERROR


def is_retryable(status_code: int) -> bool:
    """Check if a status code indicates the request should be retried."""
    return status_code in PerformanceTestingConstants.RETRYABLE_STATUS_CODES


def get_status_description(status_code: int) -> str:
    """Get a human-readable description of the status code."""
    status_descriptions = {
        # 2xx Success
        200: "OK - The request has succeeded",
        201: "Created - The request has been fulfilled and a new resource created",
        202: "Accepted - The request has been accepted for processing",
        204: "No Content - The request succeeded but there's no content to return",
        # 4xx Client Error
        400: "Bad Request - The request could not be understood by the server",
        401: "Unauthorized - Authentication is required",
        403: "Forbidden - The server understood but refused to authorize",
        404: "Not Found - The requested resource could not be found",
        409: "Conflict - The request conflicts with the current state",
        422: "Unprocessable Entity - The request was well-formed but contains semantic errors",
        429: "Too Many Requests - Rate limit exceeded",
        # 5xx Server Error
        500: "Internal Server Error - The server encountered an unexpected condition",
        502: "Bad Gateway - The server received an invalid response from upstream",
        503: "Service Unavailable - The server is currently unable to handle the request",
        504: "Gateway Timeout - The server did not receive a timely response from upstream",
    }

    return status_descriptions.get(status_code, f"HTTP {status_code}")
