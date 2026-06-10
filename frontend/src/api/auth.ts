import { api } from './client'
import type { User } from '../types'

export const getCurrentUser = () => api.get<User>('/auth/user/').then((r) => r.data)

export const logout = () => api.post('/auth/logout/')
