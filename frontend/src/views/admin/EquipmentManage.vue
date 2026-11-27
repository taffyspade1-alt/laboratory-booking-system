<template>
  <div class="app-container">
    <div class="page-header">
      <h2>设备管理</h2>
      <el-button type="primary" @click="openCreate">+ 新建设备</el-button>
    </div>
    <div class="toolbar">
      <el-select v-model="labId" clearable placeholder="按实验室筛选" style="width:200px" @change="load">
        <el-option v-for="l in labs" :key="l.id" :label="l.name" :value="l.id" />
      </el-select>
      <el-input v-model="keyword" placeholder="搜索名称/编号" clearable style="width:220px" @input="load" />
    </div>
    <el-table :data="items" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="code" label="编号" width="130" />
      <el-table-column prop="name" label="名称" min-width="150" />
      <el-table-column prop="model" label="型号" min-width="130" />
      <el-table-column prop="quantity" label="总数" width="80" />
      <el-table-column prop="available_qty" label="可用" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }"><el-tag :type="row.status==='normal'?'success':'warning'" size="small">{{ row.status }}</el-tag></template>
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

    <el-dialog v-model="dialog" :title="editing?'编辑设备':'新建设备'" width="540px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item v-if="!editing" label="所属实验室" prop="lab_id">
          <el-select v-model="form.lab_id" style="width:100%"><el-option v-for="l in labs" :key="l.id" :label="l.name" :value="l.id" /></el-select>
        </el-form-item>
        <el-form-item label="名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="编号" prop="code"><el-input v-model="form.code" :disabled="editing" /></el-form-item>
        <el-form-item label="型号"><el-input v-model="form.model" /></el-form-item>
        <el-form-item label="总数"><el-input-number v-model="form.quantity" :min="1" style="width:100%" /></el-form-item>
        <el-form-item label="可用数"><el-input-number v-model="form.available_qty" :min="0" :max="form.quantity" style="width:100%" /></el-form-item>
        <el-form-item label="状态"><el-select v-model="form.status" style="width:100%">
          <el-option label="正常" value="normal" /><el-option label="损坏" value="damaged" /><el-option label="维护中" value="maintenance" />
        </el-select></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog=false">取消</el-button><el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { equipmentApi, labApi } from '../../api'

const items=ref([]); const labs=ref([]); const total=ref(0); const page=ref(1)
const keyword=ref(''); const labId=ref(null); const loading=ref(false)
const dialog=ref(false); const editing=ref(false); const saving=ref(false); const formRef=ref()
const form=reactive({ lab_id:null,name:'',code:'',model:'',quantity:1,available_qty:1,status:'normal',description:'' })
const rules={ name:[{required:true,message:'请输入名称',trigger:'blur'}], code:[{required:true,message:'请输入编号',trigger:'blur'}] }

async function load() {
  loading.value=true
  try { const r=await equipmentApi.list({page:page.value,page_size:20,lab_id:labId.value||undefined,keyword:keyword.value||undefined}); items.value=r.items; total.value=r.total }
  finally { loading.value=false }
}
function openCreate(){ editing.value=false; Object.assign(form,{lab_id:labId.value||null,name:'',code:'',model:'',quantity:1,available_qty:1,status:'normal',description:''}); dialog.value=true }
function openEdit(row){ editing.value=true; Object.assign(form,row); dialog.value=true }
async function save(){
  await formRef.value.validate(); saving.value=true
  try{
    if(editing.value){ const {id,lab_id,created_at,...p}=form; await equipmentApi.update(id,p) }
    else await equipmentApi.create({...form})
    ElMessage.success('保存成功'); dialog.value=false; load()
  } finally { saving.value=false }
}
async function remove(row){ await ElMessageBox.confirm(`确认删除设备「${row.name}」？`,'警告',{type:'warning'}); await equipmentApi.remove(row.id); ElMessage.success('删除成功'); load() }
onMounted(async()=>{ const r=await labApi.list({page:1,page_size:100}); labs.value=r.items; await load() })
</script>
