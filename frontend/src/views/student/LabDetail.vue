<template>
  <div class="app-container">
    <el-page-header @back="$router.back()" :content="lab.name || '实验室详情'" style="margin-bottom:16px" />
    <el-row :gutter="16">
      <el-col :span="14">
        <el-card>
          <h3 style="margin-top:0">基本信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="编号">{{ lab.code }}</el-descriptions-item>
            <el-descriptions-item label="位置">{{ lab.location }}</el-descriptions-item>
            <el-descriptions-item label="容量">{{ lab.capacity }} 人</el-descriptions-item>
            <el-descriptions-item label="状态">{{ lab.status }}</el-descriptions-item>
            <el-descriptions-item label="开放时间">{{ fmt(lab.open_time) }} - {{ fmt(lab.close_time) }}</el-descriptions-item>
            <el-descriptions-item label="设备总数">{{ lab.equipment_count }} 类</el-descriptions-item>
            <el-descriptions-item label="描述" :span="2">{{ lab.description || '暂无' }}</el-descriptions-item>
          </el-descriptions>
          <h3 style="margin-top:20px">设备清单</h3>
          <el-table :data="lab.equipment" size="small" border>
            <el-table-column prop="name" label="设备名称" />
            <el-table-column prop="code" label="编号" />
            <el-table-column prop="model" label="型号" />
            <el-table-column prop="quantity" label="总数" width="70" />
            <el-table-column prop="available_qty" label="可用" width="70" />
            <el-table-column prop="status" label="状态" width="90" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card>
          <h3 style="margin-top:0">提交预约</h3>
          <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
            <el-form-item label="日期" prop="reserve_date">
              <el-date-picker v-model="form.reserve_date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width:100%" :disabled-date="disabledDate" />
            </el-form-item>
            <el-form-item label="时段" prop="times">
              <el-time-picker is-range v-model="form.times" value-format="HH:mm:ss" range-separator="至" start-placeholder="开始" end-placeholder="结束" style="width:100%" />
            </el-form-item>
            <el-form-item label="人数" prop="attendee_count">
              <el-input-number v-model="form.attendee_count" :min="1" :max="lab.capacity" style="width:100%" />
            </el-form-item>
            <el-form-item label="用途" prop="purpose">
              <el-input v-model="form.purpose" type="textarea" :rows="3" placeholder="请填写预约用途" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="width:100%" :loading="submitting" @click="submit">提交预约</el-button>
            </el-form-item>
          </el-form>
          <div class="text-muted">提交后进入待审核状态，管理员审核通过后生效。</div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { labApi, reservationApi } from '../../api'

const route = useRoute()
const lab = ref({ equipment: [], capacity: 1 })
const formRef = ref()
const submitting = ref(false)
const form = reactive({ reserve_date: '', times: [], attendee_count: 1, purpose: '' })
const rules = {
  reserve_date: [{ required: true, message: '请选择日期', trigger: 'change' }],
  times: [{ required: true, message: '请选择时段', trigger: 'change' }],
  purpose: [{ required: true, message: '请填写用途', trigger: 'blur' }]
}
function fmt(t) { return t ? t.slice(0, 5) : '' }
function disabledDate(d) { return d.getTime() < Date.now() - 86400000 }

async function load() {
  lab.value = await labApi.detail(route.params.id)
}
async function submit() {
  await formRef.value.validate()
  submitting.value = true
  try {
    await reservationApi.create({
      lab_id: Number(route.params.id),
      reserve_date: form.reserve_date,
      start_time: form.times[0],
      end_time: form.times[1],
      attendee_count: form.attendee_count,
      purpose: form.purpose
    })
    ElMessage.success('预约提交成功，等待管理员审核')
    form.purpose = ''
  } finally {
    submitting.value = false
  }
}
onMounted(load)
</script>
