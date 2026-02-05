const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        categories: [],      // 一级分类
        subDepts: [],        // 当前选中分类的子科室
        currentCategoryIndex: 0
    },

    onLoad() {
        this.loadCategories()
    },

    // 加载一级分类
    loadCategories() {
        request.get('/common/depts')
            .then((res) => {
                const allDepts = res.data
                // 筛选一级分类 (parent_id = 0)
                const categories = allDepts.filter(d => d.parent_id === 0)
                this.setData({
                    categories,
                    allDepts 
                })
                // 默认选中第一个
                if (categories.length > 0) {
                    this.selectCategory({ currentTarget: { dataset: { index: 0 } } })
                }
            })
    },

    // 选择一级分类
    selectCategory(e) {
        const index = e.currentTarget.dataset.index
        const category = this.data.categories[index]
        // 筛选该分类下的子科室
        const subDepts = this.data.allDepts.filter(d => d.parent_id === category.id)
        this.setData({
            currentCategoryIndex: index,
            subDepts
        })
    },

    // 跳转到医生列表
    goToDoctorList(e) {
        const { id, name } = e.currentTarget.dataset
        wx.navigateTo({
            url: `/pages/doctor-list/doctor-list?dept_id=${id}&dept_name=${name}`
        })
    }
})
