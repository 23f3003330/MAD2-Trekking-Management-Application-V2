import { createRouter, createWebHistory } from 'vue-router'
import { auth } from './api'

import Login from './views/Login.vue'
import Register from './views/Register.vue'
import AdminDashboard from './views/admin/AdminDashboard.vue'
import AdminTreks from './views/admin/AdminTreks.vue'
import AdminStaff from './views/admin/AdminStaff.vue'
import AdminUsers from './views/admin/AdminUsers.vue'
import AdminBookings from './views/admin/AdminBookings.vue'
import StaffDashboard from './views/staff/StaffDashboard.vue'
import StaffTrek from './views/staff/StaffTrek.vue'
import UserDashboard from './views/user/UserDashboard.vue'
import UserBookings from './views/user/UserBookings.vue'
import UserProfile from './views/user/UserProfile.vue'

// meta.role = kon sa role ye page dekh sakta hai
const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login },
  { path: '/register', component: Register },

  { path: '/admin', component: AdminDashboard, meta: { role: 'admin' } },
  { path: '/admin/treks', component: AdminTreks, meta: { role: 'admin' } },
  { path: '/admin/staff', component: AdminStaff, meta: { role: 'admin' } },
  { path: '/admin/users', component: AdminUsers, meta: { role: 'admin' } },
  { path: '/admin/bookings', component: AdminBookings, meta: { role: 'admin' } },

  { path: '/staff', component: StaffDashboard, meta: { role: 'staff' } },
  { path: '/staff/trek/:id', component: StaffTrek, meta: { role: 'staff' } },

  { path: '/user', component: UserDashboard, meta: { role: 'user' } },
  { path: '/user/bookings', component: UserBookings, meta: { role: 'user' } },
  { path: '/user/profile', component: UserProfile, meta: { role: 'user' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// role ke hisaab se dashboard ka path
export function homeFor(role) {
  if (role === 'admin') return '/admin'
  if (role === 'staff') return '/staff'
  return '/user'
}

// runs before every page change
router.beforeEach((to) => {
  const user = auth.user

  // already logged in hai toh login/register page pe mat jane do
  if ((to.path === '/login' || to.path === '/register') && user) {
    return homeFor(user.role)
  }

  // protected page hai
  if (to.meta.role) {
    if (!user) return '/login'
    // galat role wala apne dashboard pe bhej do
    if (to.meta.role !== user.role) return homeFor(user.role)
  }
})

export default router
