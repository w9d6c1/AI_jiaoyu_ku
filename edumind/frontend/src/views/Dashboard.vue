<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header><span>快速出题</span></template>
          <p>根据章节和难度自动生成试卷</p>
          <el-button type="primary" @click="$router.push('/quiz')">前往出题</el-button>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header><span>学情总览</span></template>
          <p>查看班级知识点掌握情况</p>
          <el-button type="primary" @click="$router.push('/analytics')">查看学情</el-button>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header><span>AI 答疑</span></template>
          <p>苏格拉底式思维引导</p>
          <el-button type="primary" disabled>开发中</el-button>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>
