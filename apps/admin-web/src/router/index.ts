import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: () => import('@/views/login/LoginView.vue') },
    {
      path: '/',
      component: () => import('@/layouts/MainLayout.vue'),
      redirect: '/resumes',
      children: [
        { path: 'resumes', component: () => import('@/views/resumes/ResumeListView.vue') },
        { path: 'resumes/:id', component: () => import('@/views/resumes/ResumeDetailView.vue') },
        { path: 'ingest', component: () => import('@/views/ingest/IngestView.vue') },
        { path: 'jobs', component: () => import('@/views/ingest/JobsView.vue') },
        { path: 'chat', component: () => import('@/views/chat/ChatView.vue') },
        { path: 'users', component: () => import('@/views/system/UsersView.vue') },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.path !== '/login' && !auth.isLogin) return '/login'
  if (to.path === '/login' && auth.isLogin) return '/resumes'
  if (to.path === '/users' && !auth.isAdmin) return '/resumes'
})

export default router
