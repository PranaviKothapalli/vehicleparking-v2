import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import Registerview from '@/views/Registerview.vue'
import Loginview from '@/views/Loginview.vue'
import AdminDashboard from '@/views/admin/AdminDashboard.vue'
import AddNewLot from '@/views/admin/AddNewLot.vue'
import ViewLots from '@/views/admin/ViewLots.vue'
import EditLot from '@/views/admin/EditLot.vue'
import SpotDetails from '@/views/admin/SpotDetails.vue'
import UserDashboard from '@/views/user/UserDashboard.vue'
import ManageUsers from '@/views/admin/ManageUsers.vue'
import ViewReservations from '@/views/admin/ViewReservations.vue'
import BookSpot from '@/views/user/BookSpot.vue'
import AdminSummary from '@/views/admin/AdminSummary.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // General Routes
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/register',
      name: 'register',
      component: Registerview,
    },
    {
      path: '/login',
      name: 'login',
      component: Loginview,
    },
    // Admin Routes
    {
      path: '/admindashboard',
      name: 'admindashboard',
      component: () => import('../views/admin/AdminDashboard.vue'),
    },
    {
      path: '/addnewlot',
      name: 'addnewlot',
      component: () => import('../views/admin/AddNewLot.vue'),
    },
    {
      path: '/viewlots',
      name: 'viewlots',
      component: () => import('../views/admin/ViewLots.vue'),
    },
    {
      path: '/editlot/:id',
      name: 'editlot',
      component: () => import('../views/admin/EditLot.vue'),
      props: true,
    },
    {
      path: '/spotdetails/:id',
      name: 'spotdetails',        
      component: () => import('../views/admin/SpotDetails.vue'),
    },
    {
      path: '/manageusers',
      name: 'manageusers',
      component: () => import('../views/admin/ManageUsers.vue'),
    },
    {
      path: '/viewreservations',
      name: 'viewreservations',
      component: () => import('../views/admin/ViewReservations.vue'),
    },
    {
      path: '/admin/summary',
      name: 'AdminSummary',
      component: () => import('@/views/admin/AdminSummary.vue')
    },
    {
      path: '/userdashboard',
      name: 'userdashboard',  
      component: () => import('../views/user/UserDashboard.vue'),
    },
    {
      path: '/bookspot',
      name: 'bookspot',
      component: () => import('../views/user/BookSpot.vue'),
    },
    {
      path: '/user/summary',
      name: 'UserSummary',
      component: () => import('@/views/user/UserSummary.vue')
    }
  ],
})

export default router
