<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">实验室预约系统</div>
      <el-menu :default-active="route.path" router background-color="#001529" text-color="#bfcbd9" active-text-color="#409eff">
        <el-menu-item index="/labs"><el-icon><Reading /></el-icon>实验室列表</el-menu-item>
        <el-menu-item index="/my-reservations"><el-icon><Calendar /></el-icon>我的预约</el-menu-item>
        <el-menu-group v-if="userStore.isAdmin()">
          <template #title>管理后台</template>
          <el-menu-item index="/admin/labs"><el-icon><OfficeBuilding /></el-icon>实验室管理</el-menu-item>
          <el-menu-item index="/admin/equipment"><el-icon><Monitor /></el-icon>设备管理</el-menu-item>
          <el-menu-item index="/admin/reservations"><el-icon><Checked /></el-icon>预约审核</el-menu-item>
          <el-menu-item index="/admin/users"><el-icon><User /></el-icon>用户管理</el-menu-item>
        </el-menu-group>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="breadcrumb">{{ route.meta.title || '首页' }}</div>
        <div class="user-info">
          <span>{{ userStore.user?.real_name }}（{{ userStore.isAdmin() ? '管理员' : '学生' }}）</span>
          <el-button type="danger" size="small" plain @click="handleLogout">退出</el-button>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { Reading, Calendar, OfficeBuilding, Monitor, Checked, User } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { min-height: 100vh; }
.aside { background: #001529; }
.logo { height: 60px; line-height: 60px; text-align: center; color: #fff; font-size: 17px; font-weight: 600; letter-spacing: 1px; }
.header { background: #fff; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #e4e7ed; }
.breadcrumb { font-size: 16px; font-weight: 500; }
.user-info { display: flex; align-items: center; gap: 12px; font-size: 14px; }
.main { padding: 20px; }
</style>
