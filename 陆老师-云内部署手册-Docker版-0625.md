# 云内部署手册 · Docker 版

> 陆老师 → 超哥　2026-06-25
> 把整套(后端 + 前端 + 适配层 + 被测 H5 + Chrome + Python + Node)打成 Docker 镜像,导入 W110 服务器 `docker run` 即可跑。绕开了"云内 Python 只有 3.6.8 装不了 Flask 2.x"的问题(镜像内自带 Python 3.11)。

## 一、目标机器(W110)前置确认

| 项 | 值 | 状态 |
|---|---|---|
| 主机 | W110PC01VM12 | ✅ |
| OS | Oracle Linux 7.6 | ✅ |
| Docker | 29.2.1 | ✅ |
| 架构 | x86_64 | ✅(镜像匹配) |
| Docker Root Dir | `/home/ap/docker` | ✅(在 100GB 大盘上) |
| 内存可用 | ~5 GB | ✅(Chrome 跑得动) |
| 内网模型 | `10.252.163.2:8021` HTTP 200 | ✅ |

## 二、需要的文件(从开发机传到 W110)

只需一个文件:
```
midscene-cloud-v1.tar      (~1.2 GB,镜像导出包)
```
+ 本手册。

传输方式:scp / 堡垒机文件上传 / U盘均可。

## 三、部署步骤(W110 上执行,都要 sudo)

### 3.1 导入镜像
```bash
sudo docker load -i /path/to/midscene-cloud-v1.tar
# 看到: Loaded image: midscene-cloud:v1
sudo docker images | grep midscene-cloud
```

### 3.2 启动容器
```bash
sudo docker run -d \
    --name midscene \
    --restart unless-stopped \
    -p 5001:5001 \
    -p 5173:5173 \
    --shm-size=1g \
    midscene-cloud:v1
```
说明:
- `--shm-size=1g`: Chrome 共享内存,**必须加**,否则 Chrome 启动会崩
- 适配层端口 5002 只在容器内部使用,不对外暴露(后端通过 localhost:5002 调它)

### 3.3 等容器启动(约 30 秒)
```bash
sudo docker logs -f midscene
# 看到下面三行即可:
#   [1/3] 启动适配层 :5002 ...
#   [2/3] 启动后端 Flask :5001 ...
#   [3/3] 启动前端静态服务 :5173 ...
#   ================================================
#   Midscene 云内一体化容器 已启动
```
看到「已启动」后,Ctrl+C 退出日志查看(容器继续运行)。

### 3.4 浏览器访问
```
http://<W110 服务器 IP>:5173/midscene
```
打开后,默认页面填的就是惠懂你被测系统 + 标准演示步骤,点「AI 执行」即可。

## 四、跑通验收用例(惠懂你完整链路)

页面填:
- **页面地址**: `http://<W110 IP>:5001/demo/huidongni-h5/index.html`
- **案例名称**: `惠懂你-登录申请`
- **AI 模型**: `Qwen3-VL Plus`(注:实际背后跑的是云内 `QWEN3.5-27B-V20260417`,模型走配置不绑名)
- **测试步骤**: 已有默认,或粘:
  ```
  在手机号输入框输入 13800001111
  在登录密码输入框输入 Test@2026
  点击登录按钮
  验证 进入借款申请页,显示预估可借额度和年化利率3.45%
  在企业名称输入框输入 测试小微企业有限公司
  在借款金额输入框输入 200000
  点击借款期限里的24期
  点击借款用途里的经营周转
  点击提交申请按钮
  验证 审批通过,金额200,000元、年化利率3.45%
  ```

点 **AI 执行** → 看实时步骤逐个 ✓ → 全过即云内端到端跑通。

## 五、常用运维

| 操作 | 命令 |
|------|------|
| 看运行状态 | `sudo docker ps` |
| 看日志(实时) | `sudo docker logs -f midscene` |
| 进容器排查 | `sudo docker exec -it midscene bash` |
| 停止 | `sudo docker stop midscene` |
| 启动 | `sudo docker start midscene` |
| 重启 | `sudo docker restart midscene` |
| 删除 | `sudo docker rm -f midscene` |
| 删除镜像 | `sudo docker rmi midscene-cloud:v1` |

## 六、配置调整(进容器改)

如果将来需要换模型 / 改适配层地址:
```bash
sudo docker exec -it midscene bash
cd /app/backend/midscene_poc
vi .env        # 改 MIDSCENE_MODEL_* 几个变量
exit
sudo docker restart midscene
```

## 七、防火墙(若办公电脑访问不到)

```bash
sudo firewall-cmd --permanent --add-port=5001/tcp
sudo firewall-cmd --permanent --add-port=5173/tcp
sudo firewall-cmd --reload
```

## 八、故障排查

| 症状 | 原因/解决 |
|------|---------|
| `docker load` 报 "no space left" | `/home/ap/docker` 满了,清旧镜像 `sudo docker system prune -a -f` |
| 容器起来秒退 | 看 `sudo docker logs midscene` 末尾;最常见是适配层调不通内网模型(`10.252.163.2:8021` 网络不通) |
| Chrome 启动报错 SHM | 容器启动忘加 `--shm-size=1g`,删容器重 run |
| 浏览器打不开 5173 | 检查防火墙;或 `sudo docker ps` 看端口是否映射 |
| AI 执行卡住 | 看 `sudo docker logs -f midscene`;一般是模型超时,等或重试 |

## 九、说明

- **不绑厂商**: 通过容器内置的「银行 VLM ↔ OpenAI 协议」适配层,Midscene 仍按标准 OpenAI 协议调,后端真实指向云内 `QWEN3.5-27B-V20260417`。换模型只需改容器内 `.env`。
- **数据合规**: 全程不出云内,模型在内网,无外网调用。
- **演示数据**: 容器内自带惠懂你 3 个版本(原版/强差异改版/带BUG版),已包含 demo 用例。
