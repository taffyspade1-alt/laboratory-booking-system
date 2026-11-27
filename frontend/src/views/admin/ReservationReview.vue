<template>
  <div class="app-container">
    <div class="page-header"><h2>预约审核</h2></div>
    <div class="toolbar">
      <el-select v-model="status" clearable placeholder="状态筛选" style="width:150px" @change="load">
        <el-option v-for="(label,value) in statusMap" :key="value" :label="label" :value="value" />
      </el-select>
      <el-date-picker v-model="reserveDate" type="date" value-format="YYYY-MM-DD" placeholder="预约日期" style="width:180px" @change="load" />
    </div>
    <el-table :data="items" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" width="65" />
      <el-table-column prop="real_name" label="预约人" width="100" />
      <el-table-column prop="lab_name" label="实验室" min-width="130" />
      <el-table-column label="时段" min-width="160">
        <template #default="{row}">{{ row.reserve_date }} {{ fmt(row.start_time) }}-{{ fmt(row.end_time) }}</template>
      </el-table-column>
      <el-table-column prop="attendee_count" label="人数" width="70" />
      <el-table-column prop="purpose" label="用途" min-width="140" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{row}"><el-tag :type="tagType(row.status)" size="small">{{ statusMap[row.status] }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="review_comment" label="审核意见" min-width="150" show-overflow-tooltip />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{row}">
          <template v-if="row.status==='pending'">
            <el-button type="success" link size="small" @click="review(row,'approve')">通过</el-button>
            <el-button type="danger" link size="small" @click="review(row,'reject')">拒绝</el-button>
          </template>
          <el-button v-if="row.status==='approved'" type="primary" link size="small" @click="complete(row)">完成</el-button>
          <el-button v-if="['pending','approved'].includes(row.status)" type="warning" link size="small" @click="adminCancel(row)">取消</el-button>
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

const statusMap={pending:'待审核',approved:'已通过',rejected:'已拒绝',cancelled:'已取消',completed:'已完成'}
const items=ref([]); const total=ref(0); const page=ref(1); const status=ref(''); const reserveDate=ref(''); const loading=ref(false)
function fmt(t){return t?t.slice(0,5):''}
function tagType(s){return {approved:'success',pending:'warning',rejected:'danger',cancelled:'info',completed:'success'}[s]||'info'}

async function load(){
  loading.value=true
  try{ const r=await reservationApi.list({page:page.value,page_size:20,status:status.value||undefined,reserve_date:reserveDate.value||undefined}); items.value=r.items; total.value=r.total }
  finally{ loading.value=false }
}
async function review(row,action){
  let comment = action==='approve' ? '同意' : ''
  if(action==='reject'){
    try{ const {value}=await ElMessageBox.prompt('请输入拒绝原因','拒绝预约',{inputPlaceholder:'例如：与课程冲突',inputPattern:/\S+/,inputErrorMessage:'请填写原因'}); comment=value }
    catch{ return }
  }
  await reservationApi.review(row.id,{action,comment}); ElMessage.success(action==='approve'?'已通过':'已拒绝'); load()
}
async function complete(row){ await reservationApi.complete(row.id); ElMessage.success('已标记完成'); load() }
async function adminCancel(row){ await ElMessageBox.confirm(`确认取消该预约？`,'警告',{type:'warning'}); await reservationApi.adminCancel(row.id); ElMessage.success('已取消'); load() }
onMounted(load)
</script>
