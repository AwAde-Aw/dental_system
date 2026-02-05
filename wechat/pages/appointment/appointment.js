const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        scheduleId: '',
        doctor: {},       // 医生完整信息
        workDate: '',
        timeTypeText: '',
        clinic: {},       // 门店信息
        patients: [],
        selectedPatientId: null,
        desc: ''
    },

    onLoad(options) {
        this.setData({
            scheduleId: options.schedule_id,
            workDate: options.work_date,
            timeTypeText: options.time_type_text
        })

        // 加载医生详情
        if (options.doctor_id) {
            this.loadDoctor(options.doctor_id)
        }

        // 加载门店信息
        this.loadClinic()
        this.loadPatients()
    },

    loadDoctor(doctorId) {
        request.get('/doctor/detail', { id: doctorId })
            .then((res) => {
                this.setData({ doctor: res.data })
            })
    },

    loadClinic() {
        // 获取第一个门店信息
        request.get('/clinic/list')
            .then((res) => {
                if (res.data && res.data.length > 0) {
                    this.setData({ clinic: res.data[0] })
                }
            })
    },

    loadPatients() {
        request.get('/patient/list')
            .then((res) => {
                const patients = res.data
                this.setData({ patients })
                if (patients.length > 0) {
                    const defaultPatient = patients.find(p => p.is_default) || patients[0]
                    this.setData({ selectedPatientId: defaultPatient.id })
                }
            })
    },

    selectPatient(e) {
        this.setData({ selectedPatientId: e.currentTarget.dataset.id })
    },

    onDescInput(e) {
        this.setData({ desc: e.detail.value })
    },

    goToAddPatient() {
        wx.navigateTo({ url: '/pages/patient-form/patient-form' })
    },

    onShow() {
        this.loadPatients()
    },

    submitAppointment() {
        if (!this.data.selectedPatientId) {
            wx.showToast({ title: '请选择就诊人', icon: 'none' })
            return
        }

        wx.showLoading({ title: '提交中...' })

        request.post('/appointment/submit', {
            schedule_id: this.data.scheduleId,
            patient_id: this.data.selectedPatientId,
            desc: this.data.desc,
            work_date: this.data.workDate // 传递具体日期
        })
            .then(() => {
                wx.hideLoading()
                wx.showToast({ title: '预约成功', icon: 'success' })
                setTimeout(() => {
                    wx.navigateBack({ delta: 2 })
                }, 1500)
            })
            .catch(() => {
                wx.hideLoading()
            })
    }
})
