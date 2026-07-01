from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        data = {
            'success': False,
            'error': {
                'code': response.status_code,
                'message': response.data,
            },
        }
        response.data = data
    else:
        response = Response(
            {
                'success': False,
                'error': {
                    'code': status.HTTP_500_INTERNAL_SERVER_ERROR,
                    'message': 'Internal server error',
                },
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response
