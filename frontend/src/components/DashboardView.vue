
<script setup>
import { ref, onMounted, computed } from "vue"
import api from "../api/axios"

/* ===== STATE ===== */
const notes = ref([])
const tags = ref([])
const loading = ref(true)

const newNote = ref({ title: "", content: "" })
const adding = ref(false)

const newTagName = ref("")
const tagInputFocused = ref(false)

const editingId = ref(null)
const editNote = ref({ title: "", content: "" })

/* ===== COMPUTED ===== */
const filteredTags = computed(() => {
  const q = newTagName.value.trim().toLowerCase()
  if (!q) return []
  return tags.value
    .filter(t => t.name.toLowerCase().includes(q))
    .sort((a, b) => a.name.localeCompare(b.name))
})

/* ===== UI HANDLERS ===== */
function onTagInputFocus() {
  tagInputFocused.value = true
}

function onTagInputBlur() {
  setTimeout(() => (tagInputFocused.value = false), 150)
}

/* ===== LOAD ===== */
async function loadNotes() {
  loading.value = true
  try {
    const res = await api.get("/api/dashboard/")
    notes.value = res.data
  } catch (err) {
    console.error(err)
  } finally {
    loading.value = false
  }
}

async function loadTags() {
  try {
    const res = await api.get("/api/tags/")
    tags.value = res.data
  } catch (err) {
    console.error(err)
  }
}

/* ===== TAGS ===== */
async function addTag() {
  const name = newTagName.value.trim()
  if (!name) return

  try {
    const res = await api.post("/api/tags/", { name })
    tags.value.push(res.data)
    newTagName.value = ""
  } catch {
    alert("Error creando etiqueta")
  }
}

async function addTagToNote(noteId, tagId) {
  if (!tagId) return
  try {
    await api.post(`/api/notes/${noteId}/tags/`, { tag_id: tagId })
    loadNotes()
  } catch {
    alert("Error asignando etiqueta")
  }
}

async function removeTagFromNote(noteId, tagId) {
  try {
    await api.delete(`/api/notes/${noteId}/tags/${tagId}/`)
    loadNotes()
  } catch {
    alert("Error eliminando etiqueta de la nota")
  }
}

/* ===== NOTES ===== */
async function addNote() {
  if (!newNote.value.title.trim()) return
  adding.value = true
  try {
    const res = await api.post("/api/notes/", newNote.value)
    notes.value.unshift(res.data)
    newNote.value = { title: "", content: "" }
  } catch {
    alert("Error creando nota")
  } finally {
    adding.value = false
  }
}

function startEdit(note) {
  editingId.value = note.id
  editNote.value = { title: note.title, content: note.content }
}

function cancelEdit() {
  editingId.value = null
  editNote.value = { title: "", content: "" }
}

async function saveEdit(note) {
  try {
    const res = await api.put(`/api/notes/${note.id}/`, editNote.value)
    const idx = notes.value.findIndex(n => n.id === note.id)
    if (idx !== -1) notes.value[idx] = res.data
    cancelEdit()
  } catch {
    alert("Error editando nota")
  }
}

async function deleteNote(id) {
  if (!confirm("¿Eliminar esta nota?")) return
  try {
    await api.delete(`/api/notes/${id}/`)
    notes.value = notes.value.filter(n => n.id !== id)
  } catch {
    alert("Error eliminando nota")
  }
}

/* ===== HELPERS ===== */
function sortedNoteTags(note) {
  return [...(note.tags || [])].sort((a, b) =>
    a.name.localeCompare(b.name)
  )
}

function availableTagsForNote(note) {
  const ids = new Set((note.tags || []).map(t => t.id))
  return tags.value
    .filter(tag => !ids.has(tag.id))
    .sort((a, b) => a.name.localeCompare(b.name))
}

/* ===== INIT ===== */
onMounted(() => {
  loadNotes()
  loadTags()
})
</script>

<template>
  <div class="page">
    <h2 class="title">Mis notas</h2>

    <!-- CREAR TAG -->
    <div class="tag-creator">
      <input
        v-model="newTagName"
        placeholder="Nueva etiqueta"
        maxlength="50"
        autocomplete="off"
        @focus="onTagInputFocus"
        @blur="onTagInputBlur"
      />
      <button @click="addTag">Crear etiqueta</button>

      <div
        v-if="tagInputFocused && newTagName"
        class="tag-suggestions"
      >
        <div
          v-for="tag in filteredTags"
          :key="tag.id"
          class="tag-suggestion"
        >
          <span>{{ tag.name }}</span>
          <button class="tag-remove">×</button>
        </div>

        <div
          v-if="filteredTags.length === 0"
          class="tag-suggestion-empty"
        >
          Sin coincidencias
        </div>
      </div>
    </div>

    <!-- AGREGAR NOTA -->
    <div class="add-note">
      <input v-model="newNote.title" maxlength="40" placeholder="Título" />
      <textarea
        v-model="newNote.content"
        maxlength="500"
        rows="4"
        placeholder="Contenido"
      />
      <button @click="addNote" :disabled="adding">
        {{ adding ? "Agregando..." : "Agregar nota" }}
      </button>
    </div>

    <p v-if="loading" class="status">Cargando notas…</p>

    <!-- GRID -->
    <div v-else class="notes-grid">
      <div v-for="note in notes" :key="note.id" class="note">
        <div class="note-body">
          <template v-if="editingId === note.id">
            <input v-model="editNote.title" maxlength="40" />
            <textarea v-model="editNote.content" maxlength="500" rows="5" />
          </template>

          <template v-else>
            <h3 class="note-title">{{ note.title }}</h3>
            <p class="note-text">{{ note.content }}</p>

            <div class="tags">
              <span
                v-for="tag in sortedNoteTags(note)"
                :key="tag.id"
                class="tag"
              >
                {{ tag.name }}
                <button
                  class="tag-remove"
                  @click="removeTagFromNote(note.id, tag.id)"
                >
                  ×
                </button>
              </span>
            </div>
          </template>
        </div>

        <select @change="addTagToNote(note.id, $event.target.value)">
          <option value="">Agregar etiqueta…</option>
          <option
            v-for="tag in availableTagsForNote(note)"
            :key="tag.id"
            :value="tag.id"
          >
            {{ tag.name }}
          </option>
        </select>

        <div class="note-actions">
          <template v-if="editingId === note.id">
            <button @click="saveEdit(note)">Guardar</button>
            <button @click="cancelEdit">Cancelar</button>
          </template>
          <template v-else>
            <button @click="startEdit(note)">Editar</button>
            <button class="danger" @click="deleteNote(note.id)">
              Eliminar
            </button>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page {
  padding: 24px;
  font-family: system-ui, sans-serif;
}

.title {
  text-align: center;
  margin-bottom: 20px;
}

.tag-creator {
  max-width: 420px;
  margin: 0 auto 16px;
  display: flex;
  gap: 8px;
  position: relative;
}

.tag-suggestions {
  position: absolute;
  top: 110%;
  left: 0;
  right: 0;
  background: #fff;
  border: 1px solid #ccc;
  border-radius: 6px;
  box-shadow: 0 2px 8px #0001;
  z-index: 10;
  max-height: 180px;
  overflow-y: auto;
}

.tag-suggestion {
  display: flex;
  justify-content: space-between;
  padding: 6px 10px;
  border-bottom: 1px solid #eee;
}

.tag-suggestion-empty {
  padding: 8px;
  text-align: center;
  color: #888;
}

.add-note {
  max-width: 420px;
  margin: 0 auto 32px;
  padding: 16px;
  background: #ececec;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.notes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}

.note {
  background: #e0e0e0;
  border-radius: 8px;
  padding: 14px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 6px;
}

.tag {
  background: #d0d0d0;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 0.75rem;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.note-actions {
  display: flex;
  justify-content: space-between;
  margin-top: 10px;
}

.danger {
  color: #a00000;
}

input,
textarea,
select {
  padding: 6px;
  border-radius: 4px;
  border: 1px solid #aaa;
}

.status {
  text-align: center;
  color: #666;
}

.tag-remove {
  background: none;
  border: none;
  color: #d32f2f; /* rojo */
  font-size: 0.85rem;
  font-weight: bold;
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.tag-remove:hover {
  color: #b71c1c; /* rojo un poco más oscuro */
}

.note-title,
.note-text {
  word-wrap: break-word;
  overflow-wrap: break-word;
  white-space: pre-wrap; /* respeta saltos y envuelve */
}


</style>
