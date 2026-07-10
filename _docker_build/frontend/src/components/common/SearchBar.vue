<template>
  <div class="search-bar">
    <div class="search-form">
      <input
        type="text"
        v-model="searchQuery"
        placeholder="请输入关键词搜索"
        class="search-input"
      />
      <button class="btn btn-primary" @click="handleSearch">搜索</button>
    </div>
    <div class="advanced-search" v-if="showAdvanced">
      <div class="form-row">
        <div class="form-group">
          <label>开始时间</label>
          <input type="datetime-local" v-model="searchParams.startTime" />
        </div>
        <div class="form-group">
          <label>结束时间</label>
          <input type="datetime-local" v-model="searchParams.endTime" />
        </div>
        <div class="form-group" v-if="showCreator">
          <label>创建人</label>
          <input type="text" v-model="searchParams.creator" placeholder="请输入创建人" />
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-secondary" @click="handleAdvancedSearch">高级搜索</button>
        <button class="btn" @click="resetSearch">重置</button>
      </div>
    </div>
    <button class="btn-link" @click="showAdvanced = !showAdvanced">
      {{ showAdvanced ? '收起高级搜索' : '展开高级搜索' }}
    </button>
  </div>
</template>

<script>
export default {
  name: 'SearchBar',
  props: {
    showCreator: {
      type: Boolean,
      default: true
    }
  },
  data() {
    return {
      searchQuery: '',
      showAdvanced: false,
      searchParams: {
        startTime: '',
        endTime: '',
        creator: ''
      }
    }
  },
  methods: {
    handleSearch() {
      this.$emit('search', {
        keyword: this.searchQuery,
        ...this.searchParams
      })
    },
    handleAdvancedSearch() {
      this.$emit('search', {
        keyword: this.searchQuery,
        ...this.searchParams
      })
    },
    resetSearch() {
      this.searchQuery = ''
      this.searchParams = {
        startTime: '',
        endTime: '',
        creator: ''
      }
      this.$emit('search', {
        keyword: '',
        startTime: '',
        endTime: '',
        creator: ''
      })
    }
  }
}
</script>

<style scoped>
.search-bar {
  background-color: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.search-form {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.search-input {
  flex: 1;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.advanced-search {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #e9ecef;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.form-group label {
  font-size: 0.875rem;
  font-weight: 500;
  color: #495057;
}

.form-group input {
  padding: 0.5rem;
  border: 1px solid #ced4da;
  border-radius: 4px;
  font-size: 0.875rem;
}

.form-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}

.btn-link {
  background: none;
  border: none;
  color: #007bff;
  cursor: pointer;
  font-size: 0.875rem;
  padding: 0;
  margin-top: 0.5rem;
}

.btn-link:hover {
  text-decoration: underline;
}

@media (max-width: 768px) {
  .search-form {
    flex-direction: column;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>