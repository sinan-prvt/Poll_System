from django.urls import path
from .views import (
    RegisterAPI, LoginAPI, LogoutAPI, PollListAPI, ResultsAPI, 
    PollCreateAPI, VoteAPI, MyVotesAPI
)

urlpatterns = [
    path("auth/register/", RegisterAPI.as_view()),
    path("auth/login/", LoginAPI.as_view()),
    path("auth/logout/", LogoutAPI.as_view()),

    path("polls/", PollListAPI.as_view()),
    path("polls/create/", PollCreateAPI.as_view()),
    path("polls/<int:poll_id>/vote/", VoteAPI.as_view()),
    path('polls/<int:poll_id>/results/', ResultsAPI.as_view(), name='results'),
    path('polls/my-votes/', MyVotesAPI.as_view(), name='my-votes'),
]
