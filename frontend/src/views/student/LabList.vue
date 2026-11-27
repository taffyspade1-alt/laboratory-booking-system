<template>
  <div class="app-container">
    <div class="page-header"><h2>实验室列表</h2></div>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索名称/编号/位置" clearable style="width:260px" @input="load" />
      <el-select v-model="status" placeholder="状态筛选" clearable style="width:150px" @change="load">
        <el-option label="可预约" value="available" />
        <el-option label="维护中" value="maintenance" />
        <el-option label="已关闭" value="closed" />
      </el-select>
    </div>
    <div class="card-grid" v-loading="loading">
      <el-card v-for="lab in labs" :key="lab.id" shadow="hover" class="lab-card">
        <template #header>
          <div class="card-head">
            <span class="lab-name">{{ lab.name }}</span>
            <el-tag :type="lab.status === 'available' ? 'success' : 'warning'" size="small">
              {{ lab.status === 'available' ? '可预约' : lab.status === 'maintenance' ? '维护中' : '已关闭' }}
            </el-tag>
          </div>
        </template>
        <div class="info"><span class="label">编号：</span>{{ lab.code }}</div>
        <div class="info"><span class="label">位置：</span>{{ lab.location }}</div>
        <div class="info"><span class="label">容量：</span>{{ lab.capacity }} 人</div>
        <div class="info"><span class="label">开放：</span>{{ fmt(lab.open_time) }} - {{ fmt(lab.close_time) }}</div>
        <div class="info"><span class="label">设备：</span>{{ lab.equipment_count }} 类</div>
        <div class="desc">{{ lab.description || '暂无描述' }}</div>
        <el-button type="primary" style="width:100%;margin-top:12px" @click="goDetail(lab.id)">查看详情并预约</el-button>
      </el-card>
      <el-empty v-if="!labs.length && !loading" description="没有符合条件的实验室" />
    </div>
    <div class="pagination">
      <el-pagination background layout="total, prev, pager, next" :total="total" v-model:current-page="page" :page-size="12" @current-change="load" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { labApi } from '../../api'

const router = useRouter()
const labs = ref([])
const total = ref(0)
const page = ref(1)
const keyword = ref('')
const status = ref('')
const loading = ref(false)

function fmt(t) { return t ? t.slice(0, 5) : '' }
function goDetail(id) { router.push(`/labs/${id}`) }

async function load() {
  loading.value = true
  try {
    const res = await labApi.list({ page: page.value, page_size: 12, keyword: keyword.value || undefined, status: status.value || undefined })
    labs.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>

<style scoped>
.lab-card { min-height: 250px; }
.card-head { display: flex; justify-content: space-between; align-items: center; }
.lab-name { font-weight: 600; font-size: 15px; }
.info { font-size: 13px; color: #606266; line-height: 22px; }
.label { color: #909399; }
.desc { margin-top: 8px; font-size: 12px; color: #909399; min-height: 32px; }
</style>
