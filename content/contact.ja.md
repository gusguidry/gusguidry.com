---
isCJKLanguage: true
draft: false
title: 連絡先
---

## メール

[gus@gusguidry.com](mailto:gus@gusguidry.com)。全部読みます。返信するのは一部です。

営業の方：お断りします。

## vCard

[ダウンロード](/gusguidry.vcf)、またはスキャン：

{{< qr level="low" scale=2 alt="August GuidryのvCardのQRコード" >}}
BEGIN:VCARD
VERSION:3.0
FN:August Guidry
N:Guidry;August;;;
NICKNAME:Gus
ORG:
EMAIL;TYPE=INTERNET,PREF:gus@gusguidry.com
URL:https://www.gusguidry.com
REV:2026-04-12T12:20:00Z
END:VCARD
{{< /qr >}}

## PGP

なんでも暗号化してどうぞ。

```sh
curl -sL https://gusguidry.com/gusguidry.gpg | gpg --import
gpg --fingerprint gus@gusguidry.com
```

```txt
pub   ed25519 2024-12-31 [SC]
      F3BF C18B 40FD 67F3 FCA2  B091 3CC1 1436 2B51 17F8
uid           [ultimate] August Guidry (Gus) <gus@gusguidry.com>
uid           [ultimate] August Guidry <august@augustguidry.com>
sub   cv25519 2024-12-31 [E]
```
