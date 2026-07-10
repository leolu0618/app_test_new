import { createRouter, createWebHistory } from 'vue-router' 
 
const routes = [ 
  {
    path: '/',
    redirect: '/app_auto_test'
  },
  { 
    path: '/cases', 
    name: 'CaseList', 
    component: () => import('../views/cases/CaseList.vue') 
  }, 
  { 
    path: '/cases/create', 
    name: 'CaseCreate', 
    component: () => import('../views/cases/CaseCreate.vue') 
  }, 
  { 
    path: '/cases/:id', 
    name: 'CaseDetail', 
    component: () => import('../views/cases/CaseDetail.vue') 
  }, 
  { 
    path: '/scripts', 
    name: 'ScriptList', 
    component: () => import('../views/scripts/ScriptList.vue') 
  }, 
  { 
    path: '/scripts/:id', 
    name: 'ScriptDetail', 
    component: () => import('../views/scripts/ScriptDetail.vue') 
  }, 
  { 
    path: '/reports', 
    name: 'ReportList', 
    component: () => import('../views/reports/ReportList.vue') 
  }, 
  { 
    path: '/reports/:id', 
    name: 'ReportDetail', 
    component: () => import('../views/reports/ReportDetail.vue') 
  },
  {
    path: '/execute',
    name: 'ExecuteTest',
    component: () => import('../views/ExecuteTest.vue')
  },
  {
    path: '/app_auto_test',
    name: 'MidsceneRun',
    component: () => import('../views/MidsceneRun.vue')
  },
  {
    path: '/app_auto_test/plan',
    name: 'AiPlan',
    component: () => import('../views/AiPlan.vue')
  },
  {
    path: '/app_auto_test/library',
    name: 'CasesLib',
    component: () => import('../views/CasesLib.vue')
  },
  {
    path: '/app_auto_test/test-data',
    name: 'TestDataConfig',
    component: () => import('../views/TestDataConfig.vue')
  },
  {
    path: '/app_auto_test/history',
    name: 'HistoryView',
    component: () => import('../views/HistoryView.vue')
  },
  {
    path: '/app_auto_test/config',
    name: 'ConfigCenter',
    component: () => import('../views/ConfigCenter.vue')
  },
  {
    path: '/app_auto_test/batch/:batchId',
    name: 'BatchProgress',
    component: () => import('../views/BatchProgress.vue')
  },
  {
    path: '/app_auto_test/report/:id',
    name: 'MidsceneReport',
    component: () => import('../views/ReportView.vue')
  }
]
 
const router = createRouter({ 
  history: createWebHistory(), 
  routes 
}) 
 
export default router