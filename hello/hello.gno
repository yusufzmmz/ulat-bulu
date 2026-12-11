package hello

var greeting = "halo dari ulat bulu"

func Render(path string) string {
	return "# ulat bulu\n\n" + greeting + "\n"
}

func SetGreeting(cur realm, g string) {
	greeting = g
}
