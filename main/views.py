from django.shortcuts import render
from django.http import HttpResponse


def main(request):
    print(f"@@@: {request.headers.get('User-Agent')}")
    response = HttpResponse("My site")
    return response

