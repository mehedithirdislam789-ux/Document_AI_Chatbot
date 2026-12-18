import requests


BASE_URL = "http://127.0.0.1:8000"


def call(method, path, **kwargs):

    try:

        response = requests.request(
            method,
            BASE_URL + path,
            timeout=1800,
            **kwargs
        )

    except requests.ConnectionError as error:

        raise RuntimeError(
            "The backend is not running."
        ) from error

    except requests.Timeout as error:

        raise RuntimeError(
            "The operation timed out."
        ) from error

    if not response.ok:

        try:

            detail = response.json().get(
                "detail",
                response.text
            )

        except ValueError:

            detail = response.text

        raise RuntimeError(str(detail))

    return response.json()