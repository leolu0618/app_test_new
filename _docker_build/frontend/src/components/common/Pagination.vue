<template>
  <div class="pagination">
    <button 
      class="btn pagination-btn" 
      :disabled="currentPage === 1" 
      @click="goToPage(1)"
    >
      首页
    </button>
    <button 
      class="btn pagination-btn" 
      :disabled="currentPage === 1" 
      @click="goToPage(currentPage - 1)"
    >
      上一页
    </button>
    <span class="page-info">
      第 {{ currentPage }} 页，共 {{ totalPages }} 页，总计 {{ totalItems }} 条
    </span>
    <button 
      class="btn pagination-btn" 
      :disabled="currentPage === totalPages" 
      @click="goToPage(currentPage + 1)"
    >
      下一页
    </button>
    <button 
      class="btn pagination-btn" 
      :disabled="currentPage === totalPages" 
      @click="goToPage(totalPages)"
    >
      末页
    </button>
    <div class="page-size">
        <label>每页显示：</label>
        <select :value="pageSize" @change="handlePageSizeChange">
          <option value="10">10条</option>
          <option value="20">20条</option>
          <option value="50">50条</option>
          <option value="100">100条</option>
        </select>
      </div>
  </div>
</template>

<script>
export default {
  name: 'Pagination',
  props: {
    currentPage: {
      type: Number,
      default: 1
    },
    totalItems: {
      type: Number,
      default: 0
    },
    pageSize: {
      type: Number,
      default: 10
    }
  },
  computed: {
    totalPages() {
      return Math.ceil(this.totalItems / this.pageSize) || 1
    }
  },
  methods: {
    goToPage(page) {
      if (page >= 1 && page <= this.totalPages) {
        this.$emit('page-change', page)
      }
    },
    handlePageSizeChange(event) {
      this.$emit('page-size-change', parseInt(event.target.value))
    }
  }
}
</script>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem;
  background-color: #f8f9fa;
  border-radius: 8px;
  margin-top: 1.5rem;
}

.pagination-btn {
  padding: 0.25rem 0.75rem;
  font-size: 0.875rem;
  border: 1px solid #dee2e6;
  background-color: white;
  color: #495057;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s;
}

.pagination-btn:hover:not(:disabled) {
  background-color: #e9ecef;
}

.pagination-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.page-info {
  font-size: 0.875rem;
  color: #6c757d;
  margin: 0 1rem;
}

.page-size {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
}

.page-size select {
  padding: 0.25rem;
  border: 1px solid #dee2e6;
  border-radius: 4px;
  font-size: 0.875rem;
}

@media (max-width: 768px) {
  .pagination {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }
  
  .pagination > div {
    width: 100%;
  }
  
  .page-info {
    margin: 0;
  }
  
  .page-size {
    justify-content: space-between;
  }
}
</style>