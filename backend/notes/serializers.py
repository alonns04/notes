from rest_framework import serializers
from .models import Note, Tag, NoteTag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name")


class NoteSerializer(serializers.ModelSerializer):
    tags = serializers.SerializerMethodField()

    class Meta:
        model = Note
        fields = [
            "id",
            "title",
            "content",
            "is_archived",
            "created_at",
            "updated_at",
            "tags",
        ]

    def get_tags(self, obj):
        note_tags = NoteTag.objects.filter(note=obj).select_related("tag")
        return TagSerializer(
            [nt.tag for nt in note_tags],
            many=True
        ).data
