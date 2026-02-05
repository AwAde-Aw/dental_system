const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        name: '',
        phone: '',
        selectedClinicId: null,
        selectedClinicIndex: null,
        clinicList: [],
        selectedRelation: '',
        relationList: ['本人', '父亲', '母亲', '子女', '配偶', '其他']
    },

    onLoad() {
        this.loadClinics()
    },

    loadClinics() {
        request.get('/clinic/list')
            .then((res) => {
                this.setData({ clinicList: res.data })
            })
    },

    onNameInput(e) {
        this.setData({ name: e.detail.value })
    },

    onClinicChange(e) {
        const index = e.detail.value
        const clinic = this.data.clinicList[index]
        this.setData({
            selectedClinicIndex: index,
            selectedClinicId: clinic.id
        })
    },

    onRelationChange(e) {
        this.setData({ selectedRelation: this.data.relationList[e.detail.value] })
    },

    onPhoneInput(e) {
        this.setData({ phone: e.detail.value })
    },

    onSubmit() {
        const { name, selectedClinicId, selectedRelation, phone } = this.data

        if (!name) {
            wx.showToast({ title: '请输入姓名', icon: 'none' })
            return
        }
        if (!selectedRelation) {
            wx.showToast({ title: '请选择关系', icon: 'none' })
            return
        }
        if (!phone || phone.length !== 11) {
            wx.showToast({ title: '请输入正确的手机号', icon: 'none' })
            return
        }

        wx.showLoading({ title: '提交中...' })

        request.post('/patient/create', {
            name,
            phone,
            relation: selectedRelation,
            clinic_id: selectedClinicId
        })
            .then(() => {
                wx.hideLoading()
                wx.showToast({ title: '创建成功', icon: 'success' })
                setTimeout(() => {
                    wx.navigateBack()
                }, 1500)
            })
            .catch(() => {
                wx.hideLoading()
            })
    }
})
