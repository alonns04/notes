from django.contrib.auth import authenticate, login
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

class LoginView(APIView):
    permission_classes = [AllowAny]

    @method_decorator(csrf_exempt)
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        if not username or not password:
            return Response({'success': False, 'error': 'Usuario y contraseña requeridos'}, status=400)
        user = authenticate(request, username=username, password=password)
        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response({'success': True, 'username': user.username, 'token': token.key})
        else:
            return Response({'success': False, 'error': 'Credenciales inválidas'}, status=400)
from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def health(request):
    return Response({"status": "ok"})


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .services import NoteService
from .serializers import NoteSerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    notes = NoteService().get_dashboard_notes(request.user)
    serializer = NoteSerializer(notes, many=True)
    return Response(serializer.data)

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Note
from .serializers import NoteSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_note(request):
    data = request.data.copy()
    data['user'] = request.user.id
    serializer = NoteSerializer(data=data)
    if serializer.is_valid():
        note = serializer.save(user=request.user)
        return Response(NoteSerializer(note).data, status=status.HTTP_201_CREATED)
    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# GET, PUT, DELETE para una nota específica
@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def note_detail(request, note_id):
    try:
        note = Note.objects.get(id=note_id, user=request.user)
    except Note.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = NoteSerializer(note)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = NoteSerializer(note, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

from .models import Tag, NoteTag
from .serializers import TagSerializer

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def tags(request):
    if request.method == 'GET':
        tags = Tag.objects.filter(user=request.user).order_by("name")
        serializer = TagSerializer(tags, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        name = request.data.get("name", "").strip()

        if not name:
            return Response(
                {"error": "El nombre de la etiqueta es requerido"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 🚨 CHECK CASE-INSENSITIVE
        exists = Tag.objects.filter(
            user=request.user,
            name__iexact=name
        ).exists()

        if exists:
            return Response(
                {"error": "Ya existe una etiqueta con ese nombre"},
                status=status.HTTP_400_BAD_REQUEST
            )

        tag = Tag.objects.create(
            user=request.user,
            name=name
        )

        return Response(
            TagSerializer(tag).data,
            status=status.HTTP_201_CREATED
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_tag_to_note(request, note_id):
    tag_id = request.data.get("tag_id")

    if not tag_id:
        return Response(
            {"error": "tag_id es requerido"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        note = Note.objects.get(id=note_id, user=request.user)
        tag = Tag.objects.get(id=tag_id, user=request.user)
    except (Note.DoesNotExist, Tag.DoesNotExist):
        return Response(
            {"error": "Nota o tag no encontrado"},
            status=status.HTTP_404_NOT_FOUND
        )

    relation, created = NoteTag.objects.get_or_create(
        note=note,
        tag=tag,
        user=request.user
    )

    return Response(
        {"created": created},
        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
    )


# Nuevo endpoint para eliminar NoteTag
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def remove_tag_from_note(request, note_id, tag_id):
    try:
        note_tag = NoteTag.objects.get(note_id=note_id, tag_id=tag_id, user=request.user)
    except NoteTag.DoesNotExist:
        return Response({"error": "Relacion no encontrada"}, status=status.HTTP_404_NOT_FOUND)
    note_tag.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
