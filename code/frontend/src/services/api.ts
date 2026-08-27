import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'

const API_BASE_URL = '/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem('access_token')
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }
    const url = originalRequest?.url || ''

    // Ne PAS intercepter les erreurs sur les endpoints d'authentification eux-mêmes
    // (sinon un mauvais mot de passe déclenche un reload et fait disparaître le message d'erreur)
    const isAuthEndpoint = url.includes('/auth/login/') || url.includes('/auth/refresh/') || url.includes('/auth/register/') || url.includes('/auth/logout/')

    if (error.response?.status === 401 && !originalRequest._retry && !isAuthEndpoint) {
      originalRequest._retry = true
      const refresh = localStorage.getItem('refresh_token')
      if (refresh) {
        try {
          const { data } = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh })
          localStorage.setItem('access_token', data.access)
          originalRequest.headers!.Authorization = `Bearer ${data.access}`
          return api(originalRequest)
        } catch {
          localStorage.clear()
          window.location.href = '/login'
        }
      } else {
        window.location.href = '/login'
      }
    }

    // ─── Interception des regles metier (400 / 403 avec message significatif) ─
    const status = error.response?.status
    const data: any = error.response?.data
    if ((status === 400 || status === 403) && !isAuthEndpoint) {
      const rawMsg = extractBusinessMessage(data)
      if (rawMsg) {
        showBusinessRuleFromMessage(rawMsg, status, data)
      }
    }

    return Promise.reject(error)
  },
)

// ─── Extraction du message metier depuis la reponse DRF ─────────────────────
function extractBusinessMessage(data: any): string | null {
  if (!data) return null
  if (typeof data === 'string') return data
  if (typeof data.detail === 'string') return data.detail
  if (typeof data.message === 'string') return data.message
  if (Array.isArray(data.non_field_errors) && data.non_field_errors.length) {
    return String(data.non_field_errors[0])
  }
  // DRF renvoie souvent { field: [msg1, msg2] } — prendre le premier msg trouvé
  for (const key of Object.keys(data)) {
    const v = (data as any)[key]
    if (Array.isArray(v) && v.length && typeof v[0] === 'string') return v[0]
    if (typeof v === 'string') return v
  }
  return null
}

/** Classifie le message backend et deleche la modale professionnelle. */
function showBusinessRuleFromMessage(msg: string, status: number, data: any) {
  const low = msg.toLowerCase()
  let type: 'blocked' | 'quota' | 'conflict' | 'forbidden' | 'info' = 'info'
  let title = 'Action refusée'

  if (low.includes('deja un conge') || low.includes('déjà un congé') ||
      low.includes('un seul conge annuel') || low.includes('un seul congé annuel')) {
    type = 'blocked'
    title = 'Congé annuel déjà pris'
  } else if (low.includes('chevauch') || low.includes('conflit')) {
    type = 'conflict'
    title = "Conflit d'effectif détecté"
  } else if (low.includes('30 jours') || low.includes('quota') || low.includes('solde')) {
    type = 'quota'
    title = 'Règle des 30 jours'
  } else if (status === 403 || low.includes('reserve') || low.includes('réservé') ||
             low.includes('permission') || low.includes('interdit')) {
    type = 'forbidden'
    title = 'Action non autorisée'
  }

  // Reformuler la suggestion (le backend renvoie parfois un chemin API)
  let details: string | undefined
  let actionLabel: string | undefined
  let onAction: (() => void) | undefined
  if (Array.isArray(data?.conflits) && data.conflits.length) {
    details = `${data.conflits.length} demande(s) déjà validée(s) chevauchent la période demandée. `
      + `Vous pouvez proposer un coulissement pour reporter l'un des congés en conflit sans dépasser l'effectif minimum requis.`
    actionLabel = 'Proposer un coulissement'
    onAction = () => { window.location.href = '/coulissement' }
  } else if (data?.suggestion && typeof data.suggestion === 'string'
             && !data.suggestion.includes('/api/')) {
    details = data.suggestion
  }

  // Message humain (nettoyer le libelle brut)
  let humanMsg = msg
    .replace(/\s+detecte$/i, ' détecté')
    .replace(/\bd\s+effectif\b/gi, 'd\'effectif')
    .replace(/\breserve\b/gi, 'réservé')
    .trim()
  if (type === 'conflict') {
    humanMsg = "Cette demande ne peut pas être validée en l'état : "
      + "elle créerait un sous-effectif sur la période concernée."
  } else if (type === 'blocked' && low.includes('un seul')) {
    humanMsg = "L'agent a déjà pris son congé annuel pour cette année. "
      + "Un seul congé annuel par an et par agent est autorisé."
  } else if (type === 'quota') {
    humanMsg = "Le congé annuel ASECNA doit obligatoirement durer 30 jours ouvrés (lundi–vendredi, weekends non décomptés)."
  }

  import('../components/BusinessRuleModal').then(m => {
    m.showBusinessRule({ type, title, message: humanMsg, details, actionLabel, onAction })
  })
}

// ─── Auth ────────────────────────────────────────────────────────────────────
export const authService = {
  login: async (username: string, password: string) => {
    const { data } = await api.post('/auth/login/', { username, password })
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
    return data
  },
  getProfile: async () => {
    const { data } = await api.get('/auth/me/')
    return data
  },
  logout: async () => {
    const refresh = localStorage.getItem('refresh_token')
    try { await api.post('/auth/logout/', { refresh }) } finally { localStorage.clear() }
  },
}

// ─── Employees ───────────────────────────────────────────────────────────────
export const employeesService = {
  list: (params?: Record<string, string | number>) => api.get('/employees/', { params }),
  get: (id: number) => api.get(`/employees/${id}/`),
  create: (data: Record<string, unknown>) => api.post('/employees/', data),
  update: (id: number, data: Record<string, unknown>) => api.patch(`/employees/${id}/`, data),
  desactiver: (id: number) => api.patch(`/employees/${id}/`, { is_active: false }),
  reactiver: (id: number) => api.patch(`/employees/${id}/`, { is_active: true }),
}

// ─── Congés ──────────────────────────────────────────────────────────────────
export const congesService = {
  list: (params?: Record<string, string | number>) => api.get('/conges/', { params }),
  get: (id: number) => api.get(`/conges/${id}/`),
  create: (data: Record<string, unknown>) => api.post('/conges/', data),
  valider: (id: number, commentaire = '') =>
    api.post(`/conges/${id}/valider/`, { commentaire }),
  rejeter: (id: number, motif: string) => api.post(`/conges/${id}/refuser/`, { motif }),
  refuser: (id: number, motif: string) => api.post(`/conges/${id}/refuser/`, { motif }),
  solde: (employeeId: number) => api.get(`/conges/solde/?employee=${employeeId}`),
  types: (params?: Record<string, string | number>) => api.get('/conges/types/', { params }),
}

// ─── Coulissement ─────────────────────────────────────────────────────────────
export const coulissementService = {
  conflits: (params?: Record<string, string | number>) => api.get('/coulissement/conflits/', { params }),
  propositions: (params?: Record<string, string | number>) => api.get('/coulissement/propositions/', { params }),
  calculer: (leaveRequestId: number) => api.post('/coulissement/calculer/', { leave_request_id: leaveRequestId }),
  proposer: (data: Record<string, unknown>) => api.post('/coulissement/proposer/', data),
  accepter: (id: number) => api.post(`/coulissement/propositions/${id}/accepter/`),
  refuser: (id: number, motif: string) => api.post(`/coulissement/propositions/${id}/refuser/`, { motif }),
}

// ─── Missions ─────────────────────────────────────────────────────────────────
export const missionsService = {
  list: (params?: Record<string, string | number>) => api.get('/missions/', { params }),
  get: (id: number) => api.get(`/missions/${id}/`),
  create: (data: Record<string, unknown>) => api.post('/missions/', data),
  update: (id: number, data: Record<string, unknown>) => api.patch(`/missions/${id}/`, data),
  valider: (id: number) => api.patch(`/missions/${id}/`, { statut: 'validee' }),
  terminer: (id: number) => api.patch(`/missions/${id}/`, { statut: 'terminee' }),
}

// ─── Compétences ──────────────────────────────────────────────────────────────
export const competencesService = {
  list: (params?: Record<string, string | number>) => api.get('/competences/', { params }),
  expirantes: (uniteId?: number, jours?: number) =>
    api.get('/competences/expirantes/', { params: { unite_id: uniteId, jours } }),
  parAgent: () => api.get('/competences/par_agent/'),
}

// ─── Notifications ────────────────────────────────────────────────────────────
export const notificationsService = {
  list: (params?: Record<string, string | number | boolean>) => api.get('/notifications/', { params }),
  marquerLu: (id: number) => api.post(`/notifications/${id}/marquer_lue/`),
  marquerTousLus: () => api.post('/notifications/marquer_toutes_lues/'),
  toggleFavori: (id: number) => api.post(`/notifications/${id}/toggle_favori/`),
}

// ─── Chatbot (menu guide V2 - juillet 2026) ──────────────────────────────────
// Ancienne API (Groq/Llama sur /message/) supprimee. Nouvelle API :
//   GET  /chatbot/questions/  -> catalogue des 15 questions groupees
//   POST /chatbot/ask/        -> execute un handler et retourne answer + data
export const chatbotService = {
  getQuestions: () => api.get('/chatbot/questions/'),
  ask: (code: string, params?: Record<string, unknown>) =>
    api.post('/chatbot/ask/', { code, params: params ?? {} }),
}

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const dashboardService = {
  stats: () => api.get('/employees/stats/').catch(() => ({ data: null })),
}

// ─── Horaires / Absences ─────────────────────────────────────────────────────
export const maladiesService = {
  list: (params?: Record<string, string | number>) => api.get('/horaires/maladies/', { params }),
  create: (data: Record<string, unknown>) => api.post('/horaires/maladies/', data),
  cloturer: (id: number, dateReprise?: string) =>
    api.patch(`/horaires/maladies/${id}/`, {
      statut: 'terminee',
      date_fin_reelle: dateReprise || new Date().toISOString().split('T')[0],
    }),
}

export const permissionsService = {
  types: () => api.get('/horaires/permission-types/'),
  list: (params?: Record<string, string | number>) => api.get('/horaires/permissions/', { params }),
  create: (data: Record<string, unknown>) => api.post('/horaires/permissions/', data),
  valider: (id: number) => api.patch(`/horaires/permissions/${id}/`, { statut: 'validee' }),
  refuser: (id: number, motif: string) =>
    api.patch(`/horaires/permissions/${id}/`, { statut: 'refusee', motif_refus: motif }),
}

export const alternanceService = {
  list: (params?: Record<string, string | number>) => api.get('/horaires/alternance/', { params }),
}

export const rappelsService = {
  list: () => api.get('/horaires/rappels/'),
}

export const heuresService = {
  resume: () => api.get('/heures/resume/'),
  meSemaine: () => api.get('/heures/me/semaine/'),
  agentSemaine: (id: number) => api.get(`/heures/agent/${id}/semaine/`),
  updateAgent: (id: number, heures_effectuees: number, commentaire = '') =>
    api.put(`/heures/agent/${id}/semaine/`, { heures_effectuees, commentaire }),
  resetAgent: (id: number) => api.delete(`/heures/agent/${id}/semaine/reset/`),
}
