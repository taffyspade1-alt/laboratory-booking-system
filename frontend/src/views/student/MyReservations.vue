<template>
  <div class="app-container">
    <div class="page-header">
      <h2>我的预约</h2>
      <el-select v-model="status" clearable placeholder="状态筛选" style="width:160px" @change="load">
        <el-option v-for="(label, value) in statusMap" :key="value" :label="label" :value="value" />
      </el-select>
    </div>
    <el-table :data="items" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="lab_name" label="实验室" min-width="140" />
      <el-table-column prop="lab_location" label="位置" min-width="110" />
      <el-table-column label="日期时段" min-width="170">
        <template #default="{ row }">{{ row.reserve_date }} {{ fmt(row.start_time) }}-{{ fmt(row.end_time) }}</template>
      </el-table-column>
      <el-table-column prop="attendee_count" label="人数" width="70" />
      <el-table-column prop="purpose" label="用途" min-width="140" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }"><el-tag :type="tagType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="review_comment" label="审核意见" min-width="150" show-overflow-tooltip />
      <el-table-column label="操作" width="100" fixed="right">
        <template #default="{ row }">
          <el-button v-if="['pending','approved'].includes(row.status)" type="danger" link size="small" @click="cancel(row)">取消预约</el-button>
          <span v-else class="text-muted">—</span>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination">
      <el-pagination background layout="total, prev, pager, next" :total="total" v-model:current-page="page" :page-size="20" @current-change="load" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { reservationApi } from '../../api'

const statusMap = { pending: '待审核', approved: '已通过', rejected: '已拒绝', cancelled: '已取消', completed: '已完成' }
const items = ref([])
const total = ref(0)
const page = ref(1)
const status = ref('')
const loading = ref(false)

function fmt(t) { return t ? t.slice(0, 5) : '' }
function tagType(s) { return { approved: 'success', pending: 'warning', rejected: 'danger', cancelled: 'info', completed: 'success' }[s] || 'info' }

async function load() {
  loading.value = true
  try {
    const res = await reservationApi.mine({ page: page.value, page_size: 20, status: status.value || undefined })
    items.value = res.items
    total.value = res.total
  } finally { loading.value = false }
}

async function cancel(row) {
  await ElMessageBox.confirm(`确认取消实验室「${row.lab_name}」的预约？取消后时段将释放。`, '提示', { type: 'warning' })
  await reservationApi.cancel(row.id)
  ElMessage.success('已取消')
  load()
}
onMounted(load)
</script>
