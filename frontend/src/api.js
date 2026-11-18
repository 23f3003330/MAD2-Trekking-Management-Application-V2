import axios from 'axios'
import { reactive } from 'vue'

// login info, reactive so navbar auto update ho jaye login/logout pe
export const auth = reactive({
  token: localStorage.getItem('token'),
  user: JSON.parse(localStorage.getItem('user') || 'null'),
})

export function saveLogin(token, user) {
  localStorage.setItem('token', token)
  localStorage.setItem('user', JSON.stringify(user))
  auth.token = token
  auth.user = user
}

export function logout() {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  auth.token = null
  auth.user = null
}

// one axios object for whole app
const api = axios.create({ baseURL: '/api' })

// har request ke saath token header me bhej do
api.interceptors.request.use((config) => {
  if (auth.token) {
    config.headers.Authorization = 'Bearer ' + auth.token
  }
  return config
})

// if token expired or user blocked, logout and go to login page
api.interceptors.response.use(
  (res) => res,
  (err) => {
    const status = err.response ? err.response.status : 0
    // auth.token check isliye taaki login page pe galat password pe redirect na ho
    if (auth.token && (status === 401 || (status === 403 && err.response.data.message === 'your account is blocked'))) {
      logout()
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// backend error message nikalne ke liye
export function errorMsg(err) {
  if (err.response && err.response.data) {
    return err.response.data.message || err.response.data.msg || 'something went wrong'
  }
  return 'server not reachable'
}

export default api
