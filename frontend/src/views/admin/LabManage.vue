<template>
  <div class="app-container">
    <div class="page-header">
      <h2>实验室管理</h2>
      <el-button type="primary" @click="openCreate">+ 新建实验室</el-button>
    </div>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索名称/编号/位置" clearable style="width:260px" @input="load" />
    </div>
    <el-table :data="items" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="code" label="编号" width="130" />
      <el-table-column prop="name" label="名称" min-width="150" />
      <el-table-column prop="location" label="位置" min-width="120" />
      <el-table-column prop="capacity" label="容量" width="80" />
      <el-table-column prop="equipment_count" label="设备数" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }"><el-tag :type="row.status === 'available' ? 'success' : 'warning'" size="small">{{ row.status }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination">
      <el-pagination background layout="total, prev, pager, next" :total="total" v-model:current-page="page" :page-size="20" @current-change="load" />
    </div>

    <el-dialog v-model="dialog" :title="editing ? '编辑实验室' : '新建实验室'" width="560px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="编号" prop="code"><el-input v-model="form.code" :disabled="editing" /></el-form-item>
        <el-form-item label="位置" prop="location"><el-input v-model="form.location" /></el-form-item>
        <el-form-item label="容量" prop="capacity"><el-input-number v-model="form.capacity" :min="1" style="width:100%" /></el-form-item>
        <el-form-item label="状态"><el-select v-model="form.status" style="width:100%">
          <el-option label="可预约" value="available" /><el-option label="维护中" value="maintenance" /><el-option label="已关闭" value="closed" />
        </el-select></el-form-item>
        <el-form-item label="开放时间"><el-time-picker v-model="form.open_time" value-format="HH:mm:ss" style="width:100%" /></el-form-item>
        <el-form-item label="关闭时间"><el-time-picker v-model="form.close_time" value-format="HH:mm:ss" style="width:100%" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog=false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { labApi } from '../../api'

const items = ref([]); const total = ref(0); const page = ref(1); const keyword = ref('')
const loading = ref(false); const dialog = ref(false); const editing = ref(false); const saving = ref(false)
const formRef = ref()
const form = reactive({ name:'', code:'', location:'', capacity:30, status:'available', open_time:'08:00:00', close_time:'22:00:00', description:'' })
const rules = {
  name: [{ required:true, message:'请输入名称', trigger:'blur' }],
  code: [{ required:true, message:'请输入编号', trigger:'blur' }],
  location: [{ required:true, message:'请输入位置', trigger:'blur' }]
}

async function load() {
  loading.value = true
  try { const r = await labApi.list({ page:page.value, page_size:20, keyword:keyword.value||undefined }); items.value=r.items; total.value=r.total }
  finally { loading.value=false }
}
function openCreate() {
  editing.value=false
  Object.assign(form, { name:'',code:'',location:'',capacity:30,status:'available',open_time:'08:00:00',close_time:'22:00:00',description:'' })
  dialog.value=true
}
function openEdit(row) { editing.value=true; Object.assign(form, row); dialog.value=true }
async function save() {
  await formRef.value.validate()
  saving.value=true
  try {
    const { id, created_at, equipment_count, ...payload } = form
    if (editing.value) await labApi.update(form.id, payload); else await labApi.create(payload)
    ElMessage.success('保存成功'); dialog.value=false; load()
  } finally { saving.value=false }
}
async function remove(row) {
  await ElMessageBox.confirm(`确认删除实验室「${row.name}」？`, '警告', { type:'warning' })
  await labApi.remove(row.id); ElMessage.success('删除成功'); load()
}
onMounted(load)
</script>
