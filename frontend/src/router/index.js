import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import MainLayout from '../layouts/MainLayout.vue'
import Login from '../views/Login.vue'
import LabList from '../views/student/LabList.vue'
import LabDetail from '../views/student/LabDetail.vue'
import MyReservations from '../views/student/MyReservations.vue'
import LabManage from '../views/admin/LabManage.vue'
import EquipmentManage from '../views/admin/EquipmentManage.vue'
import ReservationReview from '../views/admin/ReservationReview.vue'
import UserManage from '../views/admin/UserManage.vue'

const routes = [
  { path: '/login', name: 'Login', component: Login, meta: { public: true } },
  {
    path: '/',
    component: MainLayout,
    redirect: '/labs',
    children: [
      { path: 'labs', name: 'LabList', component: LabList, meta: { title: '实验室列表' } },
      { path: 'labs/:id', name: 'LabDetail', component: LabDetail, meta: { title: '实验室详情' } },
      { path: 'my-reservations', name: 'MyReservations', component: MyReservations, meta: { title: '我的预约' } },
      {
        path: 'admin/labs',
        name: 'AdminLabs',
        component: LabManage,
        meta: { title: '实验室管理', admin: true }
      },
      {
        path: 'admin/equipment',
        name: 'AdminEquipment',
        component: EquipmentManage,
        meta: { title: '设备管理', admin: true }
      },
      {
        path: 'admin/reservations',
        name: 'AdminReservations',
        component: ReservationReview,
        meta: { title: '预约审核', admin: true }
      },
      {
        path: 'admin/users',
        name: 'AdminUsers',
        component: UserManage,
        meta: { title: '用户管理', admin: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('lab_token')
  const user = JSON.parse(localStorage.getItem('lab_user') || 'null')
  if (to.meta.public) {
    if (token && to.path === '/login') return next('/labs')
    return next()
  }
  if (!token) {
    ElMessage.warning('请先登录')
    return next('/login')
  }
  if (to.meta.admin && user?.role !== 'admin') {
    ElMessage.error('需要管理员权限')
    return next('/labs')
  }
  next()
})

export default router
