from django.contrib.auth import logout
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def current_user(request):
    user = request.user
    return Response(
        {
            "email": user.email,
            "name": user.get_full_name() or user.get_username(),
        }
    )


@api_view(["POST"])
def logout_view(request):
    logout(request)
    return Response(status=status.HTTP_204_NO_CONTENT)
