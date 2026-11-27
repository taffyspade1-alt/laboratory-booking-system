<template>
  <div class="app-container">
    <div class="page-header">
      <h2>用户管理</h2>
      <el-button type="primary" @click="openCreate">+ 新建用户</el-button>
    </div>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索用户名/姓名/学号" clearable style="width:260px" @input="load" />
      <el-select v-model="role" clearable placeholder="角色筛选" style="width:140px" @change="load">
        <el-option label="学生" value="student" /><el-option label="管理员" value="admin" />
      </el-select>
    </div>
    <el-table :data="items" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" width="65" />
      <el-table-column prop="username" label="用户名" min-width="110" />
      <el-table-column prop="real_name" label="姓名" min-width="100" />
      <el-table-column prop="student_id" label="学号" min-width="110" />
      <el-table-column prop="role" label="角色" width="90">
        <template #default="{row}"><el-tag :type="row.role==='admin'?'danger':''" size="small">{{ row.role==='admin'?'管理员':'学生' }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="phone" label="电话" min-width="120" />
      <el-table-column prop="email" label="邮箱" min-width="160" />
      <el-table-column prop="is_active" label="状态" width="90">
        <template #default="{row}"><el-tag :type="row.is_active?'success':'info'" size="small">{{ row.is_active?'启用':'禁用' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="操作" width="160" fixed="right">
        <template #default="{row}">
          <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
          <el-button v-if="row.role!=='admin'" type="danger" link size="small" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination">
      <el-pagination background layout="total, prev, pager, next" :total="total" v-model:current-page="page" :page-size="20" @current-change="load" />
    </div>

    <el-dialog v-model="dialog" :title="editing?'编辑用户':'新建用户'" width="540px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="用户名" prop="username"><el-input v-model="form.username" :disabled="editing" /></el-form-item>
        <el-form-item v-if="!editing" label="密码" prop="password"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="姓名" prop="real_name"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="学号"><el-input v-model="form.student_id" /></el-form-item>
        <el-form-item label="角色"><el-select v-model="form.role" style="width:100%"><el-option label="学生" value="student" /><el-option label="管理员" value="admin" /></el-select></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
        <el-form-item v-if="editing" label="启用"><el-switch v-model="form.is_active" /></el-form-item>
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
import { userApi } from '../../api'

const items=ref([]); const total=ref(0); const page=ref(1); const keyword=ref(''); const role=ref('')
const loading=ref(false); const dialog=ref(false); const editing=ref(false); const saving=ref(false); const formRef=ref()
const form=reactive({username:'',password:'',real_name:'',student_id:'',role:'student',phone:'',email:'',is_active:true})
const rules={
  username:[{required:true,message:'请输入用户名',trigger:'blur'}],
  password:[{required:true,message:'请输入密码',trigger:'blur'}],
  real_name:[{required:true,message:'请输入姓名',trigger:'blur'}]
}

async function load(){
  loading.value=true
  try{ const r=await userApi.list({page:page.value,page_size:20,keyword:keyword.value||undefined,role:role.value||undefined}); items.value=r.items; total.value=r.total }
  finally{ loading.value=false }
}
function openCreate(){ editing.value=false; Object.assign(form,{username:'',password:'',real_name:'',student_id:'',role:'student',phone:'',email:'',is_active:true}); dialog.value=true }
function openEdit(row){ editing.value=true; Object.assign(form,row); dialog.value=true }
async function save(){
  await formRef.value.validate(); saving.value=true
  try{
    if(editing.value){ const {id,created_at,role:_r,...p}=form; await userApi.update(id,p) }
    else await userApi.create({username:form.username,password:form.password,real_name:form.real_name,student_id:form.student_id||null,role:form.role,phone:form.phone||null,email:form.email||null})
    ElMessage.success('保存成功'); dialog.value=false; load()
  } finally{ saving.value=false }
}
async function remove(row){ await ElMessageBox.confirm(`确认删除用户「${row.real_name}」？`,'警告',{type:'warning'}); await userApi.remove(row.id); ElMessage.success('删除成功'); load() }
onMounted(load)
</script>
