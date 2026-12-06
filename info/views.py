from django.shortcuts import render
from django.http import HttpResponse


def why(request):
    response =  HttpResponse(
    """
        <h1>My awesome site</h1>
        <p>Why it's awesome?</p>
        <ol>
            <li>It exists.</li>
            <li style="color: red;">It has colors</li>
        </ol>
    """
    )

    return response

