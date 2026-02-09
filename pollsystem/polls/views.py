from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from django.db.models import Count
from .models import Poll, Option, Vote
from .serializers import PollSerializer, VoteSerializer
from rest_framework.authentication import SessionAuthentication
from django.utils import timezone




class UnsafeSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return 



class RegisterAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        User.objects.create_user(
            username=request.data['username'],
            password=request.data['password']
        )
        return Response({"message": "registered"}, status=status.HTTP_201_CREATED)



class LoginAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        user = authenticate(
            username=request.data['username'],
            password=request.data['password']
        )
        if user:
            login(request, user)
            return Response({
                "message": "logged_in",
                "is_admin": user.is_staff or user.is_superuser
            })
        return Response({"error": "invalid"}, status=status.HTTP_400_BAD_REQUEST)



class LogoutAPI(APIView):
    authentication_classes = [UnsafeSessionAuthentication]
    def post(self, request):
        logout(request)
        return Response({"message": "logged_out"}, status=status.HTTP_200_OK)



class PollCreateAPI(APIView):
    authentication_classes = [UnsafeSessionAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        
        data = request.data
        user = request.user if request.user.is_authenticated else User.objects.filter(is_staff=True).first()
        poll = Poll.objects.create(
            question=data['question'],
            created_by=user,
            expires_at=data.get('expires_at')
        )
        
        for option_text in data['options']:
            Option.objects.create(poll=poll, text=option_text)
            
        return Response({"message": "Poll created successfully", "poll_id": poll.id}, status=status.HTTP_201_CREATED)



class PollListAPI(APIView):
    authentication_classes = [UnsafeSessionAuthentication]
    permission_classes = [AllowAny]

    def get(self, request):
        polls = Poll.objects.all()
        return Response(PollSerializer(polls, many=True).data)



class VoteAPI(APIView):
    authentication_classes = [UnsafeSessionAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, poll_id):
        try:
            poll = Poll.objects.get(id=poll_id)
            if poll.expires_at and timezone.now() > poll.expires_at:
                return Response({"error": "This poll has expired"}, status=status.HTTP_400_BAD_REQUEST)

            option_id = request.data.get('option_id')
            
            if Vote.objects.filter(user=request.user, poll=poll).exists():
                return Response({"error": "You have already voted on this poll"}, status=status.HTTP_400_BAD_REQUEST)
            
            Vote.objects.create(
                user=request.user,
                poll=poll,
                option_id=option_id
            )
            return Response({"message": "vote recorded"}, status=status.HTTP_201_CREATED)
        except Exception as e:
            print(f"VOTE ERROR: {str(e)}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)



class MyVotesAPI(APIView):
    authentication_classes = [UnsafeSessionAuthentication]
    permission_classes = [AllowAny]
    def get(self, request):
        user = request.user
        if not user.is_authenticated:
            user = User.objects.filter(is_staff=True).first()
            if not user:
                return Response([])
        
        votes = Vote.objects.filter(user=user).select_related('poll', 'option').order_by('-created_at')
        data = []
        for vote in votes:
            data.append({
                "poll_id": vote.poll.id,
                "poll_question": vote.poll.question,
                "selected_option": vote.option.text,
                "voted_at": vote.created_at
            })
        return Response(data)



class ResultsAPI(APIView):
    authentication_classes = [UnsafeSessionAuthentication]
    permission_classes = [AllowAny]

    def get(self, request, poll_id):
        options = (
            Option.objects
            .filter(poll_id=poll_id)
            .annotate(votes=Count('vote'))
        )

        total = sum(o.votes for o in options)

        results = []
        for o in options:
            results.append({
                "id": o.id,
                "option": o.text,
                "votes": o.votes,
                "percentage": round((o.votes / total) * 100, 2) if total else 0
            })

        return Response({
            "total_votes": total,
            "results": results
        })
